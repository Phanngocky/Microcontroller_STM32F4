> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 03 - Cơ sở ngôn ngữ C trong lập trình Bare-Metal|← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 05 - Bộ định thời System Tick Timer SysTick|Chương 5: Bộ định thời System Tick Timer (SysTick) →]]

---

# Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này vận dụng trực tiếp nền tảng ngôn ngữ C, con trỏ, cấu trúc và thao tác trường bit ở Chương 3 để xây dựng năng lực điều khiển **Cổng vào ra đa năng (GPIO)** trên STM32F407: kiến trúc phần cứng chân I/O (RM0090 Rev 21) và sơ đồ phân rã 4 khối (`① Chọn chế độ`, `② Ngõ ra`, `③ Ngõ vào`, `④ Kéo nội`); nguyên lý Push-Pull, Open-Drain, Floating, Pull-up/Pull-down, dội phím cơ học và chống dội hai cạnh phi khóa; ví dụ cấu hình `PA6` và hệ thống 10 thanh ghi CMSIS; đóng gói thư viện `my_gpio.h/.c` có kiểm tra tham số; cấu hình STM32CubeMX, truy ngược HAL về thanh ghi và quy trình khởi tạo an toàn; phát triển ứng dụng điều khiển tuần tự nhiều LED theo **Máy trạng thái hữu hạn (FSM)**, bộ đếm tăng/giảm, định hướng hiển thị và hệ thống bài khảo sát Debugger (`Q4.1–Q4.14`) trên Kit STM32F407VET6 (F4VE).

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. Phân tích cấu trúc phần cứng một chân GPIO trên STM32F407 (RM0090 Rev 21, Figure 25), giải thích đường tín hiệu vào/ra và vai trò 4 khối chức năng (`①–④`).
> 2. Phân biệt Push-Pull với Open-Drain; giải thích trạng thái Floating, Pull-up/Pull-down, Active-High/Active-Low, đặc tính sườn `OSPEEDR`, giới hạn dòng điện theo Datasheet và hiện tượng dội phím cơ học.
> 3. Trình bày trạng thái sau Reset và chức năng, địa chỉ, offset, trường bit của 10 thanh ghi GPIO [RM0090 Rev 21, Mục 8.4.11 – Table 40].
> 4. Tính toán và cấu hình đúng các trường bit `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR`; phân biệt đọc `IDR`, ghi `ODR` và đặt/xóa đơn lẻ qua `BSRR`.
> 5. Thực hiện đọc tín hiệu đầu vào (`PA0`, `PE3`, `PE4`) và điều khiển đầu ra (`PA6`, `PA7`) xuyên suốt 3 cấp độ: thanh ghi trực tiếp, CMSIS-Device (đóng gói `my_gpio.h/.c`) và STM32Cube HAL.
> 6. Áp dụng quy trình khởi tạo an toàn tránh lóe sáng tải Active-Low, phân biệt phát hiện mức với sự kiện nhấn đã chống dội hai cạnh phi khóa.
> 7. Sử dụng Debugger (Keil MDK / STM32CubeIDE) quan sát, đối chiếu giá trị thanh ghi và mã Disassembly với trạng thái vật lý trên Kit F4VE.
> 8. Xây dựng chương trình điều khiển số đa mô-đun có đọc nút nhấn, máy trạng thái (FSM), điều khiển tuần tự nhiều LED, bộ đếm tăng/giảm và mở rộng hiển thị cơ bản.

> [!NOTE] **Kiến thức cần có và liên kết trực tiếp từ Chương 3**
> - Chương 1 & Chương 2: Bus AHB1, bản đồ bộ nhớ 4 GB và cơ chế cấp xung Clock Gating (`RCC->AHB1ENR`).
> - Chương 3 (Mục 3.5 – 3.11): Kiểu `uint32_t`, biểu diễn nhị phân/hexa, con trỏ `volatile`, cấu trúc `GPIO_TypeDef`, tính `Base + Offset`, cập nhật trường 2-bit (`Bit Field`) và tổ chức mô-đun `.h/.c` được vận dụng trực tiếp trên bài toán xuyên suốt **`WK_UP (PA0) → LED1 (PA6)`** ở chương này.

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 04–06):**
> - **Kế thừa từ Chương 02 & 03:** Cơ chế cấp xung nhịp ngoại vi `RCC->AHB1ENR` (Chương 02); con trỏ cấu trúc CMSIS-Device, từ khóa `volatile`, mặt nạ bit và tổ chức `.h/.c` (Chương 03).
> - **Phạm vi bắt buộc:** Chỉ sử dụng LED onboard (`PA6`, `PA7`, Active-Low) và nút nhấn onboard (`PA0` Active-High; `PE3`, `PE4` Active-Low) trên Kit F4VE; nắm vững 3 cấp độ lập trình (thanh ghi trực tiếp → thư viện tự xây dựng trên CMSIS-Device → HAL). Các mở rộng hiển thị ngoài (LED 7 đoạn, LCD 16×2) thuộc học phần Ghép nối ngoại vi.
> - **Chuẩn bị cho chương sau:** Thao tác đọc nút nhấn bằng **Polling** và nhu cầu tạo trễ chính xác không chặn CPU dẫn trực tiếp sang Chương 05 (SysTick) và Chương 06 (EXTI/NVIC).

## 4.1 Kiến trúc phần cứng và hệ thống thanh ghi GPIO

### 4.1.1 Kiến trúc phần cứng của chân GPIO trên STM32F407

Khác với một công tắc điện tử đơn giản nối trực tiếp CPU ra vỏ chip, mỗi chân GPIO của STM32F407 là một nút giao tiếp đa cấu hình có thể lập trình độc lập bằng phần mềm:

- **Phân biệt 4 lớp khái niệm của một chân I/O:** Cần tách bạch **chân vật lý trên vỏ IC** (*physical pin* của gói LQFP100), **chân logic trong cổng GPIO** (ví dụ `PA6`), **thanh ghi điều khiển** (`GPIOA->ODR` chỉ chốt trạng thái logic yêu cầu ở tầng lái) và **tín hiệu điện thực tế trên mạch** (điện áp đo được phụ thuộc kiểu mạch, trở kéo và tải ngoài).
- **Linh hoạt hướng tín hiệu:** Từng chân trong cổng 16-bit có thể cấu hình độc lập làm **ngõ vào (Input)** hoặc **ngõ ra (Output)**. Ngay cả khi cấu hình ngõ ra (đặc biệt ở chế độ Open-Drain), đường đệm ngõ vào vẫn nối song song tới chân vật lý nên CPU đọc lại được mức điện áp thực tế trên đường dây — tuy nhiên điều này không đồng nghĩa mọi chế độ GPIO đều là giao tiếp hai chiều tự động.
- **Đa cấu trúc điện học và bảo vệ:** Tầng ngõ ra chuyển đổi được giữa **Push-Pull** và **Open-Drain** kèm 4 mức độ dốc sườn (`OSPEEDR`); phía ngõ vào tích hợp **mạch Schmitt Trigger** và **điện trở kéo nội (`PUPDR`)**. Ngoài GPIO số, chân có thể chuyển sang **chức năng thay thế (`AF0–AF15`)** hoặc **Analog**. Chỉ **một số chân đạt chuẩn `FT`** (*Five-volt tolerant*, cần tra bảng Pinout của Datasheet DS8626) mới chịu được điện áp `5 V` theo đúng điều kiện nguồn cấp; thanh ghi `LCKR` cho phép khóa cấu hình chống ghi nhầm.

Để đáp ứng đồng thời các đặc thù trên trong cùng một chân vật lý, nhà sản xuất thiết kế mạch phần cứng bên trong mỗi chân I/O như sơ đồ tổng quát ở **Hình 4.1**:

<div align="center">

![Sơ đồ cấu trúc tổng quát một chân I/O chịu điện áp 5 V trên STM32F407](../images/ch04/fig_04_1_gpio_5v_tolerant.png)

*Hình 4.1 – Cấu trúc phần cứng tổng quát một chân I/O chịu điện áp `5 V` trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 25 – "Basic structure of a five-volt tolerant I/O port bit").*

</div>

### 4.1.2 Sơ đồ khối và chức năng các khối

Sơ đồ phần cứng gốc ở Hình 4.1 thể hiện đầy đủ mọi đường mạch từ mức transistor (cặp P-MOS/N-MOS, diode bảo vệ ESD, nhánh Analog, bộ ghép kênh AF, Schmitt Trigger và điện trở kéo nội). Tuy nhiên, khi mới tiếp cận GPIO cơ bản, việc đọc trực tiếp toàn bộ sơ đồ này dễ gây quá tải vì chứa nhiều nhánh thuộc các chương sau.

Vì vậy, ta lược bớt các nhánh chuyên sâu trên Hình 4.1 và gom phần điều khiển GPIO cốt lõi thành **4 khối chức năng ①–④** trên **Hình 4.2**. Bốn khối này ánh xạ trực tiếp với các thanh ghi và hàm HAL trong chương này:

<div align="center">

![Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO](../images/ch04/fig_04_1b_gpio_4blocks.png)

*Hình 4.2 – Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO: Khối ① Chọn chế độ, Khối ② Tầng lái ngõ ra, Khối ③ Tầng đệm ngõ vào và Khối ④ Điện trở kéo nội (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Bốn khối chức năng trên Hình 4.2 không hoạt động tách rời mà phối hợp quanh cùng một nút chân I/O vật lý:

- **Khối ① – Chọn chế độ (*I/O configuration*):** Dùng `MODER` (và `AFRL`/`AFRH`) điều phối toàn bộ đường tín hiệu tới chân vật lý. Khối này quyết định kích hoạt **Khối ②** (Output), ngắt Khối ② để nhận tín hiệu qua **Khối ③** (Input), chuyển quyền cho ngoại vi (AF) hoặc ngắt mạch số và **Khối ④** cho chế độ Analog.
- **Khối ② – Tầng lái ngõ ra (*Output driver*):** Nhận dữ liệu từ `ODR`/`BSRR` để điều khiển cặp P-MOS/N-MOS theo chế độ Push-Pull hoặc Open-Drain (`OTYPER`) cùng độ dốc sườn (`OSPEEDR`). Khối này đấu song song với **Khối ③** tại chân vật lý; khi chuyển sang chế độ Input, Khối ② ngắt (trở kháng cao) để không cản trở tín hiệu vào.
- **Khối ③ – Tầng đệm ngõ vào (*Input driver – Schmitt trigger*):** Chuyển điện áp tại chân thành mức logic `0`/`1` qua mạch Schmitt Trigger chống nhiễu ngưỡng rồi chốt vào `IDR`. Nhờ đấu song song với **Khối ②**, ngay cả khi chân ở chế độ Output (đặc biệt Open-Drain), Khối ③ vẫn đọc ngược được mức điện áp thực tế tại chân.
- **Khối ④ – Điện trở kéo nội (*Pull-up / Pull-down*):** Đóng/ngắt điện trở kéo lên $V_{DD}$ hoặc kéo xuống $V_{SS}$ qua `PUPDR` để cố định mức áp nền trên chân. Khối này phối hợp trực tiếp với **Khối ③** nhằm chống thả nổi (*Floating*) khi làm Input, và có thể hỗ trợ kéo lên nhẹ cho chế độ Open-Drain của **Khối ②** (tự ngắt khi chọn Analog).

*(Các nhánh ngoài phạm vi Chương 4 trên Hình 4.1: **diode bảo vệ ESD** xem Datasheet STM32F407xx. **Bộ ghép kênh AF** cho Timer xem Chương 7–9; nhánh UART/I2C/SPI và **đường Analog** nối ADC/DAC thuộc học phần Ghép nối ngoại vi.)*

| Khối | Tên trong RM0090 Rev 21 | Thanh ghi / bit liên quan | Trường / Hàm HAL tương ứng |
| :-: | :--- | :--- | :--- |
| **① Chọn chế độ** | *I/O configuration, alternate function selection* | `MODER`, `AFRL`, `AFRH` | `GPIO_InitTypeDef.Mode`, `.Alternate` |
| **② Ngõ ra** | *Output driver, output control* | `ODR`, `BSRR`, `OTYPER`, `OSPEEDR` | `HAL_GPIO_WritePin()`, `.Mode` (`PP`/`OD`), `.Speed` |
| **③ Ngõ vào** | *Input driver (Schmitt trigger)* | `IDR` | `HAL_GPIO_ReadPin()` |
| **④ Kéo nội** | *Pull-up / pull-down* | `PUPDR` | `GPIO_InitTypeDef.Pull` |

*Bảng 4.1 – Bảng đối chiếu 4 khối chức năng GPIO giữa sơ đồ RM0090, thanh ghi CMSIS và thư viện HAL.*

Khi cấu hình một chân GPIO thực tế, ta lần lượt trả lời 7 câu hỏi sau để chọn đúng khối phần cứng và thanh ghi tương ứng ở Mục 4.1.5:

| Bước | Câu hỏi thiết kế cần giải quyết | Khối (`①–④`) | Thanh ghi đích |
| :-: | :--- | :-: | :--- |
| **1** | Chân làm Input, Output, chức năng thay thế (AF) hay Analog? | **①** | `MODER` |
| **2** | Nếu là Output (hoặc AF), dùng tầng lái Push-Pull hay Open-Drain? | **②** | `OTYPER` |
| **3** | Đặc tính độ dốc sườn chuyển mạch cần mức nào? | **②** | `OSPEEDR` |
| **4** | Trạng thái áp nghỉ mặc định của chân khi hở mạch là gì? | **④** | `PUPDR` |
| **5** | Đọc trạng thái điện áp thực tế tại chân qua đâu? | **③** | `IDR` |
| **6** | Xuất hoặc đặt/xóa mức logic đầu ra bằng thanh ghi nào? | **②** | `ODR` / `BSRR` |
| **7** | Nếu chọn chế độ AF, ngoại vi nội ánh xạ mã `AF0–AF15` nào? | **①** | `AFR[0]` / `AFR[1]` |

*Bảng 4.2 – Trình tự 7 bước chọn thanh ghi GPIO theo 4 khối chức năng.*

### 4.1.3 Nguyên lý hoạt động chi tiết của các khối chức năng

Từ sơ đồ 4 khối ở Hình 4.2, ta phân tích cụ thể cơ chế điện học của từng nhóm khối trước khi áp dụng vào ví dụ cấu hình đầu tiên.

#### 1. Khối ② – Tầng lái ngõ ra (Push-Pull, Open-Drain, tốc độ sườn và giới hạn dòng)

Tầng lái ngõ ra dùng cặp transistor P-MOS (phía trên) và N-MOS (phía dưới) để áp đặt trạng thái lên chân vật lý theo hai chế độ (Hình 4.3 và Hình 4.4):

<div align="center">

![Cấu trúc mạch ngõ ra cực máng hở Open-Drain với Transistor N-MOS](../images/ch04/fig_04_3_open_drain_circuit.png)

*Hình 4.3 – Cấu trúc mạch ngõ ra cực máng hở (Open-Drain Output) thuộc Khối ② với Transistor N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

<div align="center">

![Cấu trúc mạch ngõ ra đẩy kéo Push-Pull với cặp Transistor P-MOS và N-MOS](../images/ch04/fig_04_4_push_pull_circuit.png)

*Hình 4.4 – Cấu trúc mạch ngõ ra đẩy-kéo (Push-Pull Output) thuộc Khối ② với cặp Transistor P-MOS và N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

- **Chế độ Push-Pull (Đẩy-Kéo):** P-MOS và N-MOS hoạt động luân phiên. Khi xuất mức `1`, P-MOS dẫn nối chân lên $V_{DD}$ (**cấp dòng – Source**). Khi xuất mức `0`, N-MOS dẫn kéo chân xuống $V_{SS}$ (**rút dòng – Sink**). Chế độ này phù hợp để lái LED, mạch đệm Relay và tín hiệu số thông thường.
- **Chế độ Open-Drain (Cực máng hở):** P-MOS bị ngắt hoàn toàn; chỉ N-MOS kéo chân xuống `0 V` khi xuất mức `0`. Khi xuất mức `1`, N-MOS ngắt và chân vào trạng thái trở kháng cao (**High-Z**) — bản thân chân Open-Drain **không tự tạo được mức HIGH**, mà phụ thuộc điện trở kéo lên ngoài và nguồn kéo lên:
  1. **Phối hợp mức điện áp (Level Shifting):** Có thể nối trở kéo lên nguồn `5 V` ngoài, nhưng **chỉ áp dụng cho chân chịu 5 V (ký hiệu `FT` trong Datasheet DS8626)**. Mạch phải đáp ứng đúng giới hạn *Absolute Maximum Ratings* (nguồn $V_{DD}$ đã cấp hợp lệ, không vượt $V_{DD} + 4\text{ V}$, tắt trở kéo nội) và không áp dụng cho chân `TTa` hoặc chân thường `3,3 V`.
  2. **Nối dây dạng AND (Wired-AND):** Cho phép nhiều thiết bị dùng chung đường tín hiệu có trở kéo lên ngoài như bus I2C hoặc 1-Wire *(chỉ dùng minh họa nguyên lý tại đây; thực hành giao thức ở Giai đoạn 3)*.

| Tiêu chí so sánh | Push-Pull (`OTYPER = 0`) | Open-Drain (`OTYPER = 1`) |
|:---|:---|:---|
| **Cấu tạo tầng lái** | Cặp P-MOS (kéo lên) và N-MOS (kéo xuống) | Chỉ dùng N-MOS kéo xuống (P-MOS ngắt) |
| **Xuất mức logic `0`** | Chủ động kéo xuống GND (`0 V`) | Chủ động kéo xuống GND (`0 V`) |
| **Xuất mức logic `1`** | Chủ động kéo lên `VDD` (`3,3 V`) | Ngắt transistor (High-Z); cần trở kéo lên ngoài để đạt mức HIGH |
| **Ứng dụng tiêu biểu** | Lái LED, tín hiệu điều khiển logic thông thường | Bus dây chung (Wired-AND), phối hợp mức áp trên chân `FT` |

*Bảng 4.3 – So sánh trực tiếp hai chế độ tầng lái ngõ ra Push-Pull và Open-Drain.*

> [!WARNING] **Giới hạn dòng chân GPIO (Datasheet STM32F407xx DS8626, Section 5):**
> Giá trị **25 mA** mỗi chân là **giới hạn chịu đựng tuyệt đối (Absolute Maximum Rating)**, không phải dòng làm việc liên tục khuyến nghị. Trong điều kiện thử nghiệm tiêu chuẩn, mức điện áp `V_OL` / `V_OH` được đảm bảo ở dòng cỡ `±8 mA` (tới `±20 mA` sẽ gây sụt áp lớn hơn). Ngoài ra, **tổng dòng qua các chân nguồn $V_{DD}$ / $V_{SS}$ toàn chip bị giới hạn ở 120 mA**. Với tải lớn (rơ-le, động cơ, cụm LED), bắt buộc dùng transistor hoặc IC đệm.

- **Tốc độ sườn chuyển mạch (`OSPEEDR`):** `OSPEEDR` điều khiển **đặc tính độ dốc sườn chuyển mạch** của tầng lái GPIO, **không phải** thanh ghi thiết lập trực tiếp tốc độ Baud của UART hay tần số xung nhịp SPI. Tăng mức tốc độ làm sườn dốc hơn nhưng cũng tăng dòng đỉnh và nhiễu điện từ (EMI), nên không phải cứ chọn `Very High` là tốt hơn.

#### 2. Khối ③ và Khối ④ – Tầng đệm ngõ vào, điện trở kéo nội và hiện tượng dội phím

Khi cấu hình chân làm ngõ vào (`Input`), tầng lái ngõ ra (Khối ②) bị ngắt; tín hiệu đi qua **Khối ③** và được cố định mức nghỉ bởi **Khối ④**:
- **Mạch Schmitt Trigger (Khối ③):** Có đặc tính trễ ngưỡng (Hysteresis) giữa ngưỡng chuyển lên và ngưỡng chuyển xuống, giúp giảm nhiễu khi tín hiệu biến đổi chậm rồi chốt vào thanh ghi `IDR`.
- **Trạng thái thả nổi (Floating):** Nếu chân Input chọn `No pull` (`PUPDR = 00`) và không có nguồn áp ngoài xác định, ngõ vào CMOS trở kháng cao dễ bắt nhiễu khiến `IDR` nhảy bất định giữa `0` và `1`.
- **Điện trở kéo nội (Khối ④ – `PUPDR`):** Giá trị điển hình khoảng `40 kΩ` (dải tham khảo `30 kΩ – 50 kΩ` theo Datasheet DS8626). Cần phân biệt rành mạch: **Active-High / Active-Low** mô tả cực tính tác động của linh kiện, còn **Pull-up / Pull-down** cố định mức điện áp nghỉ khi nút hở (không đồng nhất Active-Low với Open-Drain).
- **Hiện tượng dội phím cơ học (Key Bouncing):** Khi nhấn hoặc nhả nút cơ khí, tiếp điểm kim loại đóng/mở nhiều lần trong một khoảng ngắn (dải **`5 ms – 20 ms`** chỉ là **khoảng tham khảo** trên nút xúc giác phổ thông; độ dài thực phụ thuộc cấu tạo linh kiện và có thể đo trực tiếp bằng Oscilloscope ở **Lab 04B**). Sơ đồ mạch 3 nút nhấn trên Kit F4VE cùng dạng sóng dội hai cạnh được minh họa trên **Hình 4.5**:

<div align="center">

![Mạch nút nhấn Pull-down PA0, Pull-up PE3/PE4 trên Kit F4VE và dạng sóng dội phím hai cạnh](../images/ch04/fig_04_pullup_pulldown_debounce.png)

*Hình 4.5 – Sơ đồ mạch tương đương ba nút nhấn trên Kit F4VE (Pull-down cho `WK_UP`, Pull-up cho `K0`/`K1`) và dạng sóng dội tiếp điểm cơ học trước/sau khi lọc chống dội hai cạnh.*

</div>

| Nút nhấn trên Kit F4VE | Chân MCU | Mạch đấu nối khi nhấn | Trạng thái nhấn | Cấu hình trở kéo nội (`PUPDR`) |
|:---:|:---:|:---|:---:|:---:|
| **`WK_UP`** | `PA0` | Nối lên `3,3 V` | **Active-High (`1`)** | `Pull-down` (`10`) |
| **`K0`** | `PE4` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |
| **`K1`** | `PE3` | Nối xuống `GND` | **Active-Low (`0`)** | `Pull-up` (`01`) |

*Bảng 4.4 – Tổng hợp đặc tính điện và cấu hình trở kéo cho ba nút nhấn trên Kit F4VE.*

#### 3. Khối ① – Chọn chế độ và trạng thái GPIO sau Reset

Ngay sau khi vi điều khiển Reset, hầu hết các chân GPIO đều ở chế độ **Input Floating (`MODER = 00`, `PUPDR = 00`)**. Riêng 5 chân mặc định dành cho giao diện nạp và gỡ lỗi **JTAG/SWD** (`PA13`, `PA14`, `PA15`, `PB3`, `PB4`) được phần cứng gán sẵn sang chế độ **Alternate Function (`AF0`)** với tốc độ và trở kéo riêng như tổng hợp trong Bảng 4.5 [RM0090 Rev 21, Mục 8.4.1–8.4.4]:

| Cổng GPIO | `MODER` sau Reset | `OSPEEDR` sau Reset | `PUPDR` sau Reset | Giải thích các bit khác `0` |
| :-: | :-: | :-: | :-: | :--- |
| **`GPIOA`** | `0xA800 0000` | `0x0C00 0000` | `0x6400 0000` | `PA15/14/13` = AF0 (`JTDI`, `SWCLK`, `SWDIO`); `PA13` Very High Speed; `PA15/13` Pull-up, `PA14` Pull-down |
| **`GPIOB`** | `0x0000 0280` | `0x0000 00C0` | `0x0000 0100` | `PB4/PB3` = AF0 (`NJTRST`, `JTDO`); `PB3` Very High Speed; `PB4` Pull-up |
| **`GPIOC`..`I`** | `0x0000 0000` | `0x0000 0000` | `0x0000 0000` | Toàn bộ 16 chân ở trạng thái Input Floating, Low Speed |

*Bảng 4.5 – Trạng thái mặc định sau Reset của các thanh ghi cấu hình GPIO trên STM32F407 (Phỏng theo RM0090 Rev 21, Mục 8.4.1–8.4.4, trang 284–285).*

*(Các thanh ghi `OTYPER`, `ODR`, `BSRR`, `LCKR`, `AFRL`, `AFRH` đều có giá trị Reset bằng `0x0000 0000`; riêng `IDR` phụ thuộc mức điện áp thực tế tại chân.)*

### 4.1.4 Ví dụ cấu hình ngõ ra Push-Pull

Sau khi nắm nguyên lý 4 khối chức năng, ta xét ngay bài toán điều khiển **LED1 (`D1 – PA6`, Active-Low)** trên Kit F4VE (**Hình 4.6**) trước khi đi vào toàn bộ 10 thanh ghi. Đây là ví dụ đơn giản nhất khi cấu hình một chân GPIO làm ngõ ra, vì chỉ cần kích hoạt **Khối ①** và **Khối ②**; Khối ③ và Khối ④ giữ ở trạng thái nghỉ.

<div align="center">

![Đường tín hiệu khi cấu hình PA6 làm ngõ ra Push-Pull kích hoạt Khối 1 và Khối 2](../images/ch04/fig_04_pa6_minimal_path.png)

*Hình 4.6 – Đường tín hiệu thực tế khi cấu hình `PA6` làm ngõ ra Push-Pull điều khiển LED1: chỉ kích hoạt Khối ① (`MODER6 = 01`) và Khối ② (`OTYPER6 = 0`, `BSRR`), Khối ③ và ④ giữ trạng thái nghỉ (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Trình tự cấu hình và điều khiển an toàn tách rõ thành hai phần (luôn nạp mức nghỉ `HIGH` trước khi chuyển sang Output để tránh lóe LED lúc khởi tạo):

```c
/* ===== PHẦN A: CẤU HÌNH AN TOÀN CHÂN PA6 LÀM NGÕ RA PUSH-PULL ===== */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;                       /* 1. Cấp clock GPIOA */
(void)RCC->AHB1ENR;                                        /* Đồng bộ trễ bus AHB1 */

GPIOA->BSRR   = (1UL << 6);                                /* 2. Nạp trước mức nghỉ HIGH (LED1 tắt) */
GPIOA->MODER  = (GPIOA->MODER & ~(3UL << 12)) | (1UL << 12); /* 3. Khối ①: MODER6 [13:12] = 01 (Output) */
GPIOA->OTYPER &= ~(1UL << 6);                              /* 4. Khối ②: OTYPER6 = 0 (Push-Pull) */

/* ===== PHẦN B: ĐIỀU KHIỂN BẬT / TẮT LED1 (Active-Low) BẰNG BSRR ===== */
GPIOA->BSRR = (1UL << (6U + 16U));                         /* BR6 = 1 -> PA6 = 0 V   -> LED1 SÁNG */
GPIOA->BSRR = (1UL << 6);                                  /* BS6 = 1 -> PA6 = 3,3 V -> LED1 TẮT  */
```

> [!TIP] **Quan sát nhanh trên Debugger:**
> Chạy từng bước (Step Over) hai dòng ghi `BSRR` ở trên và mở cửa sổ thanh ghi `GPIOA` (*System Viewer* trên Keil MDK hoặc *SFRs* trên STM32CubeIDE). Ta sẽ thấy `ODR[6]` đổi `1 → 0 → 1` cùng lúc LED D1 sáng rồi tắt, còn `BSRR` luôn đọc ra `0` vì là thanh ghi chỉ ghi (thực hành chi tiết ở bài **Q4.2**, Mục 4.6.3).

### 4.1.5 Hệ thống 10 thanh ghi GPIO chuẩn CMSIS

Mỗi cổng GPIO trên bus AHB1 gồm **10 thanh ghi 32-bit** liên tiếp theo cấu trúc `GPIO_TypeDef` [RM0090 Rev 21, Mục 8.4.11 – Table 40, trang 290–291], gắn trực tiếp với 4 khối chức năng ở Hình 4.2:

| Offset | Thanh ghi (CMSIS) | Khối (`①–④`) | Tên đầy đủ | Chức năng chính |
| :-: | :--- | :-: | :--- | :--- |
| `+0x00` | `GPIOx->MODER` | **①** | Port mode register | Chế độ chân (`Input`, `Output`, `AF`, `Analog`) – 2 bit/chân |
| `+0x04` | `GPIOx->OTYPER` | **②** | Port output type register | Kiểu ngõ ra (`Push-Pull` / `Open-Drain`) – 1 bit/chân |
| `+0x08` | `GPIOx->OSPEEDR` | **②** | Port output speed register | Độ dốc sườn chuyển mạch (4 mức) – 2 bit/chân |
| `+0x0C` | `GPIOx->PUPDR` | **④** | Port pull-up/pull-down register | Trở kéo nội (`No pull`, `Pull-up`, `Pull-down`) – 2 bit/chân |
| `+0x10` | `GPIOx->IDR` | **③** | Port input data register | Đọc mức logic thực tế tại 16 chân (Read-only) |
| `+0x14` | `GPIOx->ODR` | **②** | Port output data register | Đọc/Ghi thanh ghi chốt dữ liệu ngõ ra |
| `+0x18` | `GPIOx->BSRR` | **②** | Port bit set/reset register | Đặt/Xóa từng bit đơn lẻ (Write-only, tránh RMW) |
| `+0x1C` | `GPIOx->LCKR` | **①–④** | Port configuration lock register | Khóa các thanh ghi cấu hình cho tới lần Reset kế tiếp |
| `+0x20` | `GPIOx->AFR[0]` | **①** | Alternate function low (`AFRL`) | Chọn chức năng thay thế `AF0–AF15` cho chân 0–7 (4 bit/chân) |
| `+0x24` | `GPIOx->AFR[1]` | **①** | Alternate function high (`AFRH`) | Chọn chức năng thay thế `AF0–AF15` cho chân 8–15 (4 bit/chân) |

*Bảng 4.6 – Bản đồ 10 thanh ghi 32-bit của mỗi cổng GPIO gắn với 4 khối chức năng (Phỏng theo RM0090 Rev 21, Mục 8.4.11 – Table 40).*

> [!WARNING] **Điều kiện tiên quyết – Cấp xung nhịp ngoại vi (`RCC->AHB1ENR`):**
> Theo [RM0090 Rev 21, Chương 7, Mục 7.3.10, trang 244], xung nhịp đến mọi cổng GPIO trên bus AHB1 mặc định bị ngắt sau Reset (Clock Gating). Trước khi truy cập bất kỳ cổng nào, ta bắt buộc bật bit tương ứng trong `RCC->AHB1ENR` (`0x4002 3830`): `GPIOAEN` (Bit 0) đến `GPIOEEN` (Bit 4), `GPIOHEN` (Bit 7), kèm lệnh đọc giả `(void)RCC->AHB1ENR;` để đồng bộ bus. Nếu chưa bật clock, thao tác đọc/ghi thanh ghi GPIO sẽ không có hiệu lực.

> [!NOTE] **Đối chiếu phần cứng với Kit STM32F407VET6 (Gói vỏ LQFP100):**
> - **Gói vỏ LQFP100 (82 chân I/O khả dụng):** Năm cổng `GPIOA–GPIOE` đưa ra đủ 16 chân/cổng (`80` chân); `GPIOH` chỉ đưa ra 2 chân (`PH0`, `PH1` nối thạch anh 8 MHz); các cổng `GPIOF`, `GPIOG`, `GPIOI` không có chân vật lý trên package LQFP100.
> - **Linh kiện gắn sẵn trên Kit F4VE:** `PA13`/`PA14` nối mạch nạp **SWD** (`SWDIO`/`SWCLK`); **LED1 (`D1 – PA6`)** và **LED2 (`D3 – PA7`)** là **Active-Low**; nút **`WK_UP` (`PA0`)** là **Active-High**; nút **`K0` (`PE4`)** và **`K1` (`PE3`)** là **Active-Low**.

#### Chi tiết bản đồ bit các thanh ghi chính

1. **`GPIOx->MODER` (Khối ①, `+0x00`):** `00` = Input, `01` = Output, `10` = Alternate Function, `11` = Analog (Hình 4.7).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_MODER theo RM0090 Rev 21](../images/ch04/fig_04_6_gpio_moder.png)

*Hình 4.7 – Bản đồ thanh ghi `GPIOx_MODER` (thuộc Khối ①; Phỏng theo RM0090 Rev 21, Mục 8.4.1).*

</div>

2. **`GPIOx->OTYPER` (Khối ②, `+0x04`):** `0` = Push-Pull (mặc định), `1` = Open-Drain (Hình 4.8).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OTYPER theo RM0090 Rev 21](../images/ch04/fig_04_7_gpio_otyper.png)

*Hình 4.8 – Bản đồ thanh ghi `GPIOx_OTYPER` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.2).*

</div>

3. **`GPIOx->OSPEEDR` (Khối ②, `+0x08`):** Chọn 4 mức đặc tính sườn chuyển mạch theo Hình 4.9 và Bảng 4.7.

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OSPEEDR theo RM0090 Rev 21](../images/ch04/fig_04_8_gpio_ospeedr.png)

*Hình 4.9 – Bản đồ thanh ghi `GPIOx_OSPEEDR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.3).*

</div>

| Mã 2-bit | Mức tốc độ (RM0090 / HAL) | Đặc tính sườn chuyển mạch | Hướng lựa chọn theo đặc tính tải |
| :-: | :--- | :--- | :--- |
| `00` | `Low speed` (`GPIO_SPEED_FREQ_LOW`) | Sườn chậm và êm nhất, dòng đỉnh và nhiễu EMI thấp nhất | LED đơn, nút nhấn, tín hiệu điều khiển chậm |
| `01` | `Medium speed` (`GPIO_SPEED_FREQ_MEDIUM`) | Độ dốc sườn trung bình | Tín hiệu số có yêu cầu chuyển mạch vừa |
| `10` | `High speed` (`GPIO_SPEED_FREQ_HIGH`) | Sườn chuyển mạch nhanh hơn | Đường tín hiệu cần cạnh xung dốc (PWM tần số cao, xung đo) |
| `11` | `Very high speed` (`GPIO_SPEED_FREQ_VERY_HIGH`) | Sườn dốc nhất theo giới hạn GPIO (dễ gây dội sóng/EMI) | Đường tín hiệu tốc độ cao có thiết kế PCB và kiểm soát tải điện dung `C_L` chặt chẽ |

*Bảng 4.7 – Bốn mức đặc tính sườn chuyển mạch trong thanh ghi `GPIOx_OSPEEDR` (lưu ý: `OSPEEDR` không thiết lập trực tiếp baud rate hay tần số truyền của giao tiếp).*

4. **`GPIOx->PUPDR` (Khối ④, `+0x0C`):** `00` = No pull, `01` = Pull-up, `10` = Pull-down, `11` = Reserved (Hình 4.10). Ví dụ trên Kit F4VE:
   - Bật **Pull-down (`10`)** cho `WK_UP` (`PA0`): `GPIOA->PUPDR = (GPIOA->PUPDR & ~(3UL << 0)) | (2UL << 0);`
   - Bật **Pull-up (`01`)** cho `K1` (`PE3`, vị trí `3 × 2 = 6`): `GPIOE->PUPDR = (GPIOE->PUPDR & ~(3UL << 6)) | (1UL << 6);`

<div align="center">

![Bản đồ bit và bảng cấu hình thanh ghi GPIOx_PUPDR trên STM32F407](../images/ch04/fig_04_9_gpio_pupdr.png)

*Hình 4.10 – Bản đồ thanh ghi và bảng cấu hình `GPIOx_PUPDR` (thuộc Khối ④; Phỏng theo RM0090 Rev 21, Mục 8.4.4).*

</div>

5. **`GPIOx->IDR` (Khối ③, `+0x10`):** Thanh ghi chỉ đọc phản ánh **mức logic đo được thực tế tại 16 chân vật lý** (Hình 4.11). Cần phân biệt rõ: `ODR` lưu giá trị chốt đầu ra do CPU yêu cầu, còn `IDR` phản ánh điện áp thật tại chân (ngay cả khi chân đang là Output, nếu mạch ngoài kéo ghì chân Open-Drain hoặc chập tải, `IDR` có thể khác `ODR` — `IDR` không phải bản sao đơn thuần của `ODR`).

<div align="center">

![Bản đồ bit thanh ghi ngõ vào GPIOx_IDR theo RM0090 Rev 21](../images/ch04/fig_04_10_gpio_idr.png)

*Hình 4.11 – Bản đồ thanh ghi `GPIOx_IDR` (thuộc Khối ③; Phỏng theo RM0090 Rev 21, Mục 8.4.5).*

</div>

6. **`GPIOx->ODR` (`+0x14`) và `GPIOx->BSRR` (`+0x18`, đều thuộc Khối ② – Hình 4.12 và Hình 4.13):**
   - Sửa bit trên `ODR` bằng `|=` hoặc `&= ~` thực hiện chu trình 3 bước **Read-Modify-Write (`LDR → ORR/BIC → STR`)**. Nếu `main()` vừa đọc `ODR`, một ngắt ISR xen ngang cập nhật bit của chân khác trên cùng cổng, rồi `main()` ghi đè giá trị cũ đã sửa xuống lại thì cập nhật của ISR bị mất (lỗi tranh chấp **Race Condition**).
   - Thanh ghi chỉ ghi **`BSRR`** tách thành 16 bit thấp `BS[15:0]` (ghi `1` để SET lên `3,3 V`) và 16 bit cao `BR[15:0]` (ghi `1` để RESET về `0 V`; nếu ghi `1` cả hai, `BS` được ưu tiên theo RM0090). Một lần ghi **`BSRR`** cho phép đặt/xóa các bit đầu ra được chỉ định mà không cần chu trình đọc–sửa–ghi trên `ODR`, giúp tránh kiểu tranh chấp mất cập nhật giữa các thao tác độc lập trên các chân khác nhau cùng cổng. Tuy nhiên, không nên hiểu nhầm rằng `BSRR` tự bảo đảm tính nguyên tử cho mọi chuỗi thao tác phần mềm phức tạp hay hỗ trợ Toggle trực tiếp.

<div align="center">

![Bản đồ bit thanh ghi dữ liệu ngõ ra GPIOx_ODR theo RM0090 Rev 21](../images/ch04/fig_04_11_gpio_odr.png)

*Hình 4.12 – Bản đồ thanh ghi `GPIOx_ODR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.6).*

</div>

<div align="center">

![Bản đồ bit thanh ghi đặt xóa đơn lẻ GPIOx_BSRR theo RM0090 Rev 21](../images/ch04/fig_04_12_gpio_bsrr.png)

*Hình 4.13 – Bản đồ thanh ghi `GPIOx_BSRR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.7).*

</div>

7. **`GPIOx->LCKR` (`+0x1C`):** Khóa các thanh ghi **cấu hình** (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFRL`, `AFRH`) tới lần Reset kế tiếp qua chuỗi khóa bit `LCKK`; không khóa dữ liệu `IDR`/`ODR`/`BSRR`.
8. **`GPIOx->AFR[0]` (`AFRL`, `+0x20`) & `GPIOx->AFR[1]` (`AFRH`, `+0x24`, thuộc Khối ①):** Chọn 1 trong 16 chức năng thay thế `AF0–AF15` cho STM32F405xx/07xx theo Bảng 4.8 (ví dụ `PA9` làm `USART1_TX` ghi `0x7` vào `AFR[1]` bit `[7:4]`):

| Mã 4-bit | Ký hiệu | Ngoại vi ánh xạ trên STM32F405xx/07xx (RM0090 Rev 21, Figure 26) |
| :-: | :-: | :--- |
| `0000` | `AF0` | Hệ thống (`SWD`/`JTAG`, `RTC_50Hz`, `MCO1`/`MCO2`) |
| `0001` | `AF1` | `TIM1`, `TIM2` |
| `0010` | `AF2` | `TIM3`, `TIM4`, `TIM5` |
| `0011` | `AF3` | `TIM8`, `TIM9`, `TIM10`, `TIM11` |
| `0100` | `AF4` | `I2C1`, `I2C2`, `I2C3` |
| `0101` | `AF5` | `SPI1`, `SPI2` / `I2S2` |
| `0110` | `AF6` | `SPI3` / `I2S3` |
| `0111` | `AF7` | `USART1`, `USART2`, `USART3` |
| `1000` | `AF8` | `UART4`, `UART5`, `USART6` |
| `1001` | `AF9` | `CAN1`, `CAN2`, `TIM12`, `TIM13`, `TIM14` |
| `1010` | `AF10` | `USB OTG_FS`, `USB OTG_HS` |
| `1011` | `AF11` | `ETH` (Ethernet MII / RMII) |
| `1100` | `AF12` | `FSMC`, `SDIO`, `OTG_HS` (chế độ FS) |
| `1101` | `AF13` | `DCMI` (Camera interface) |
| `1110` | `AF14` | Không sử dụng trên STM32F407 |
| `1111` | `AF15` | `EVENTOUT` |

*Bảng 4.8 – Bảng đầy đủ 16 nhóm chức năng thay thế `AF0–AF15` trên STM32F405xx/07xx (Phỏng theo RM0090 Rev 21, Figure 26, trang 275). Lưu ý: không phải mọi chân đều hỗ trợ mọi mã AF; luôn tra bảng Alternate Function Mapping theo đúng chân và gói vỏ LQFP100 trong Datasheet DS8626.*

---

## 4.2 Lập trình GPIO bằng thanh ghi và đóng gói thư viện CMSIS

### 4.2.1 Điều khiển chân GPIO

Vận dụng lập trình Bare-metal hoàn chỉnh để điều khiển nhấp nháy **LED1 ở chân `PA6`** trên Kit F4VE (mở rộng từ Mục 4.1.4). Chương trình tuân thủ quy tắc **nạp sẵn mức tắt `HIGH` (`3,3 V`) qua `BSRR` trước khi chuyển `PA6` sang Output** để tránh lóe sáng LED giả lúc cấp nguồn:

```c
/* ==============================================================================
 * BÀI MẪU BARE-METAL: NHẤP NHÁY LED1 (PA6 - Active-Low) BẰNG THANH GHI CMSIS
 * Kit mục tiêu: STM32F407VET6 (F4VE) | Tham chiếu: RM0090 Rev 21 (Ch.7 & Ch.8)
 * ============================================================================== */
#include "stm32f4xx.h"

/* Hàm trễ minh họa bằng vòng lặp phần mềm (không chính xác thời gian; chỉ dùng ở Ch.4,
 * từ Chương 5 thay bằng SysTick và Chương 7 thay bằng Timer phần cứng) */
static void delay_approx(volatile uint32_t count) {
    while (count--) {
        for (volatile uint32_t i = 0; i < 3000U; i++) {
            __asm("NOP");
        }
    }
}

int main(void) {
    /* Bước 1: Cấp xung nhịp GPIOA trên bus AHB1 [RM0090 Rev 21, Mục 7.3.10] */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
    (void)RCC->AHB1ENR;                      /* Đọc đồng bộ tín hiệu cấp clock trên bus */

    /* Bước 2: Nạp sẵn mức HIGH (TẮT LED1 Active-Low) trước khi bật Output */
    GPIOA->BSRR = (1UL << 6);

    /* Bước 3: Khối ①②④ — PA6 = Output (01), Push-Pull (0), Low Speed (00), No Pull (00) */
    GPIOA->MODER   &= ~(0x3UL << 12);
    GPIOA->MODER   |=  (0x1UL << 12);
    GPIOA->OTYPER  &= ~(1UL << 6);
    GPIOA->OSPEEDR &= ~(0x3UL << 12);
    GPIOA->PUPDR   &= ~(0x3UL << 12);

    /* Bước 4: Vòng lặp điều khiển bằng BSRR (ghi đơn lẻ, tránh Read-Modify-Write) */
    while (1) {
        GPIOA->BSRR = (1UL << (6 + 16));     /* BR6 = 1 -> PA6 = 0 V -> LED1 SÁNG */
        delay_approx(500);

        GPIOA->BSRR = (1UL << 6);            /* BS6 = 1 -> PA6 = 3,3 V -> LED1 TẮT */
        delay_approx(500);
    }
}
```

> [!NOTE] **Giới hạn của `delay_approx()` và kiểm chứng 5 điểm dừng trên Debugger:**
> Vòng lặp `delay_approx()` chỉ dùng minh họa ban đầu vì thời gian trễ phụ thuộc tần số CPU, mức tối ưu hóa compiler (`-O0`/`-O2`) và mã máy sinh ra, đồng thời khóa cứng CPU khiến chương trình không thể vừa nhấp nháy LED vừa đọc nút nhấn nhạy bén (từ Chương 5 thay bằng SysTick và Chương 7 bằng Timer). Đặt 5 Breakpoint tương ứng trong `main()` để kiểm chứng:
>
> | Điểm dừng Breakpoint | Thanh ghi quan sát (*System Viewer / SFRs*) | Giá trị mong đợi |
> | :--- | :--- | :--- |
> | Sau Bước 1 (bật clock) | `RCC->AHB1ENR` | Bit `0` (`GPIOAEN`) = `1` |
> | Sau Bước 2 (nạp mức nghỉ) | `GPIOA->ODR` | `ODR[6]` = `1` (LED1 sẵn sàng ở trạng thái Tắt) |
> | Sau Bước 3 (cấu hình PA6) | `GPIOA->MODER`, `OTYPER` | `MODER[13:12]` = `01`, `OTYPER[6]` = `0` |
> | Sau lệnh bật LED (`BSRR` bit 22) | `GPIOA->ODR` và LED D1 | `ODR[6]` = `0`, đèn LED D1 sáng |
> | Sau lệnh tắt LED (`BSRR` bit 6) | `GPIOA->ODR` và LED D1 | `ODR[6]` = `1`, đèn LED D1 tắt |

### 4.2.2 Đóng gói thư viện GPIO mức CMSIS

Khi xây dựng thư viện mức thấp không phụ thuộc HAL (dùng trong bài tập phân loại Mức 3), bên cạnh việc gom thao tác thanh ghi của 4 khối vào cặp tệp `.h/.c`, một driver có cấu trúc tốt cần **kiểm tra tính hợp lệ của tham số đầu vào** (`port != NULL`, `pin <= 15`, `mode`/`pull` nằm trong phạm vi hợp lệ) trước khi dịch bit và trả về mã trạng thái rõ ràng (`MyGPIO_Status_t`):

```c
/* ==================== FILE: my_gpio.h ==================== */
#ifndef MY_GPIO_H
#define MY_GPIO_H

#include <stddef.h>
#include "stm32f4xx.h"

typedef enum { MY_GPIO_OK = 0, MY_GPIO_ERROR = 1 }                                  MyGPIO_Status_t;
typedef enum { MY_GPIO_IN = 0, MY_GPIO_OUT = 1, MY_GPIO_AF = 2, MY_GPIO_ANALOG = 3 } MyGpioMode_t;
typedef enum { MY_GPIO_NOPULL = 0, MY_GPIO_PULLUP = 1, MY_GPIO_PULLDOWN = 2 }       MyGpioPull_t;

MyGPIO_Status_t MyGPIO_EnableClock(GPIO_TypeDef *port);
MyGPIO_Status_t MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                                 uint8_t open_drain, MyGpioPull_t pull);
MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level);
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin);
uint8_t         MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin);

#endif /* MY_GPIO_H */
```

```c
/* ==================== FILE: my_gpio.c ==================== */
#include "my_gpio.h"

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
    if ((port == NULL) || (pin > 15U) || (mode > MY_GPIO_ANALOG) || (pull > MY_GPIO_PULLDOWN)) {
        return MY_GPIO_ERROR;
    }
    uint32_t shift2 = (uint32_t)pin * 2U;
    port->MODER   = (port->MODER   & ~(0x3UL << shift2)) | ((uint32_t)mode << shift2);
    port->OTYPER  = (port->OTYPER  & ~(1UL << pin))      | ((uint32_t)(open_drain ? 1U : 0U) << pin);
    port->OSPEEDR &= ~(0x3UL << shift2);                 /* Low speed mặc định */
    port->PUPDR   = (port->PUPDR   & ~(0x3UL << shift2)) | ((uint32_t)pull << shift2);
    return MY_GPIO_OK;
}

MyGPIO_Status_t MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level) {
    if ((port == NULL) || (pin > 15U)) { return MY_GPIO_ERROR; }
    port->BSRR = level ? (1UL << pin) : (1UL << (pin + 16U));
    return MY_GPIO_OK;
}

/* Lưu ý: đọc ODR rồi ghi BSRR có khoảng hở giữa hai lệnh -> KHÔNG phải toggle phần cứng nguyên tử
 * nếu nhiều ngữ cảnh (main & ISR) cùng đảo chung một chân */
MyGPIO_Status_t MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin) {
    if ((port == NULL) || (pin > 15U)) { return MY_GPIO_ERROR; }
    uint32_t mask = (1UL << pin);
    uint32_t odr  = port->ODR;
    port->BSRR    = ((odr & mask) << 16U) | (~odr & mask);
    return MY_GPIO_OK;
}

uint8_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin) {
    if ((port == NULL) || (pin > 15U)) { return 0U; }
    return (port->IDR & (1UL << pin)) ? 1U : 0U;
}
```

---

## 4.3 Cấu hình CubeMX và lập trình GPIO bằng STM32Cube HAL

### 4.3.1 Khởi tạo dự án và cấu hình chân GPIO trên STM32CubeMX

1. **Chọn vi điều khiển (`MCU Selector`):** Tìm và chọn mã chip **`STM32F407VETx`** của Kit F4VE (Hình 4.14).

<div align="center">

![Chọn vi điều khiển STM32F407VET6 trên STM32CubeMX](../images/ch04/cubemx_01_mcu_selector.png)

*Hình 4.14 – Lựa chọn vi điều khiển STM32F407VET6 trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

2. **Bật mạch nạp SWD (`System Core → SYS → Debug = Serial Wire`):** Bảo vệ `PA13`/`PA14` khỏi bị cấu hình nhầm thành GPIO thường (Hình 4.15).

<div align="center">

![Cấu hình giao diện nạp gỡ lỗi Serial Wire trên STM32CubeMX](../images/ch04/cubemx_02_sys_swd.png)

*Hình 4.15 – Cấu hình mạch nạp gỡ lỗi Serial Wire (SWD) trong mục System Core/SYS (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

3. **Bật thạch anh ngoài 8 MHz (`System Core → RCC → HSE = Crystal/Ceramic Resonator`):** Kích hoạt hai chân `PH0`/`PH1` cho thạch anh 8 MHz trên Kit F4VE (Hình 4.16).

<div align="center">

![Kích hoạt thạch anh ngoài HSE trong mục RCC của STM32CubeMX](../images/ch04/cubemx_03_rcc_hse.png)

*Hình 4.16 – Kích hoạt thạch anh ngoài HSE trong mục RCC (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

4. **Gán và tinh chỉnh chân `PA6` (`GPIO_Output`):** Chọn **GPIO Output Level = High** (tắt sẵn LED1 Active-Low lúc khởi động), **Mode = Output Push Pull**, **Pull = No pull-up/down**, **Speed = Low** (Hình 4.17 và Hình 4.18).

<div align="center">

![Cấu hình chân PA6 làm GPIO_Output trên STM32CubeMX](../images/ch04/cubemx_04_pa6_pinout.png)

*Hình 4.17 – Thiết lập chân `PA6` làm `GPIO_Output` trên sơ đồ chân Pinout (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Tinh chỉnh thông số ngõ ra GPIO cho chân PA6 trên STM32CubeMX](../images/ch04/cubemx_05_pa6_config.png)

*Hình 4.18 – Tinh chỉnh thông số ngõ ra cho chân `PA6` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

5. **Thiết lập Clock Tree `168 MHz` và sinh mã (`Project Manager`):** Cấu hình nhanh `HSE = 8 MHz → PLLCLK → HCLK = 168 MHz` theo quy chuẩn đã phân tích chi tiết ở **Chương 2** (Hình 4.19). Trong `Project Manager`, chọn Toolchain (`MDK-ARM` hoặc `STM32CubeIDE`), bật tùy chọn tách riêng cặp `.c/.h` cho từng ngoại vi rồi nhấn **GENERATE CODE** (Hình 4.20 và Hình 4.21).
   - **Kiểm tra cấu trúc mã do CubeMX sinh ra (truy ngược về thanh ghi):** Sau khi mở dự án, sinh viên cần định vị chính xác: hàm `main()` (gọi `HAL_Init()`, `SystemClock_Config()`, `MX_GPIO_Init()`), cấu trúc `GPIO_InitTypeDef` và lệnh `HAL_GPIO_Init()` trong `gpio.c`, và các khối đánh dấu `/* USER CODE BEGIN ... */` – `/* USER CODE END ... */` (chỉ viết mã người dùng trong các khối này để không bị xóa khi sinh lại mã).

<div align="center">

![Cấu hình cây xung nhịp HCLK 168 MHz trên STM32CubeMX](../images/ch04/cubemx_06_clock_168mhz.png)

*Hình 4.19 – Cấu hình cây xung nhịp đạt tần số `HCLK = 168 MHz` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Thiết lập dự án và Toolchain trong Project Manager của STM32CubeMX](../images/ch04/cubemx_07_project_manager.png)

*Hình 4.20 – Thiết lập dự án và chọn Toolchain/IDE trong Project Manager (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Cây thư mục dự án STM32F407 sinh tự động trên Keil MDK-ARM](../images/ch04/keil_08_project_tree.png)

*Hình 4.21 – Cấu trúc cây thư mục dự án sinh tự động trên Keil MDK-ARM (Nguồn: Chụp giao diện Keil MDK).*

</div>

### 4.3.2 Ánh xạ `GPIO_InitTypeDef`, các hàm HAL lõi và chống dội phím

Luồng ánh xạ từ lớp thư viện HAL xuống đúng các thanh ghi của 4 khối GPIO được tổng hợp trên Hình 4.22:

<div align="center">

![Ánh xạ cấu trúc GPIO_InitTypeDef và các hàm HAL GPIO xuống thanh ghi phần cứng](../images/ch04/fig_04_19_hal_gpio_register_map.png)

*Hình 4.22 – Mối liên hệ trực tiếp giữa cấu trúc `GPIO_InitTypeDef`, các hàm vận hành STM32Cube HAL và tập thanh ghi phần cứng GPIO/RCC (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

Bản chất phần cứng bên dưới ba hàm vận hành lõi của HAL khớp hoàn toàn với `my_gpio.c` ở Mục 4.2.2:
- **`HAL_GPIO_WritePin(GPIOx, GPIO_Pin, PinState)`:** Ghi đơn lẻ vào `GPIOx->BSRR` (`GPIO_Pin` khi `SET`, `(uint32_t)GPIO_Pin << 16U` khi `RESET`).
- **`HAL_GPIO_TogglePin(GPIOx, GPIO_Pin)`:** Trên STM32CubeF4 hiện hành, hàm đọc `odr = GPIOx->ODR` rồi ghi `GPIOx->BSRR = ((odr & pin) << 16U) | (~odr & pin)`. Do vẫn có bước đọc `ODR` trước khi ghi `BSRR`, thao tác này không bảo đảm nguyên tử nếu nhiều ngữ cảnh cùng đảo **một** chân.
- **`HAL_GPIO_ReadPin(GPIOx, GPIO_Pin)`:** Kiểm tra `(GPIOx->IDR & GPIO_Pin) != 0` để trả về `GPIO_PIN_SET` hoặc `GPIO_PIN_RESET` (chỉ đọc **một** chân mỗi lần gọi).

**Hai cơ chế đặc trưng dùng xuyên suốt thư viện STM32Cube HAL (từ Chương 4 đến Chương 10):**

1. **Nhóm Macro thao tác mặt nạ bit (Bitmask Macros trong `stm32f4xx.h`):** Bên dưới mọi hàm HAL là bộ macro chuẩn hóa truy cập thanh ghi: `SET_BIT(REG, BIT)` (đặt bit), `CLEAR_BIT(REG, BIT)` (xóa bit), `READ_BIT(REG, BIT)` (đọc bit) và **`MODIFY_REG(REG, CLEARMASK, SETMASK)`**. Macro `MODIFY_REG` xóa các bit cũ theo `CLEARMASK` rồi nạp giá trị mới `SETMASK` trong một biểu thức, kết hợp hằng mặt nạ CMSIS (`_Pos`, `_Msk` và `GPIO_PIN_x = 1U << x`).
2. **Cơ chế trả về trạng thái `HAL_StatusTypeDef` (`HAL_OK`) và kiểm tra tham số `assert_param()`:**
   - **Phân biệt kiểu trả về thực tế của các hàm HAL GPIO:** Không phải mọi hàm HAL đều trả về `HAL_StatusTypeDef`. Cụ thể trong nhóm GPIO: `HAL_GPIO_Init()`, `HAL_GPIO_WritePin()` và `HAL_GPIO_TogglePin()` có kiểu trả về **`void`**; `HAL_GPIO_ReadPin()` trả về **`GPIO_PinState`** (`GPIO_PIN_SET`/`GPIO_PIN_RESET`); chỉ **`HAL_GPIO_LockPin()`** (cùng phần lớn hàm khởi tạo/truyền nhận ngoại vi khác như `HAL_Init()`, `HAL_RCC_ClockConfig()`, `HAL_TIM_Base_Init()`, `HAL_UART_Transmit()`) trả về **`HAL_StatusTypeDef`** gồm 4 mã (`stm32f4xx_hal_def.h`):
     - `HAL_OK` (`0x00U`): hàm HAL hoàn tất thành công theo logic kiểm tra nội bộ của hàm đó *(không mặc nhiên hiểu là toàn bộ mạch ngoài đều hoạt động đúng)*.
     - `HAL_ERROR` (`0x01U`): lỗi tham số, sai trình tự hoặc không xác nhận được trạng thái mong đợi.
     - `HAL_BUSY` (`0x02U`): ngoại vi đang bị khóa (`__HAL_LOCK`) bởi một phiên làm việc khác chưa kết thúc.
     - `HAL_TIMEOUT` (`0x03U`): quá hạn chờ `Timeout` (đếm theo `HAL_GetTick()`) mà cờ phần cứng chưa đáp ứng.
   - **Cách vận hành bên trong hàm HAL (đối chiếu theo gói STM32CubeF4 v1.27+ / v1.28):** Khi phân tích bất kỳ hàm HAL nào, sinh viên truy ngược theo 3 lớp: *Mã ứng dụng gọi API HAL → Mã nguồn HAL đọc/ghi thanh ghi → Thanh ghi tác động mạch phần cứng*. Các hàm HAL thường đi qua kiểm tra tham số `assert_param()` (`IS_GPIO_PIN()`, `IS_GPIO_MODE()`; kích hoạt khi bật `USE_FULL_ASSERT`), kiểm tra khóa tài nguyên, thao tác thanh ghi có `Timeout` và trả mã trạng thái.
   - **Phân tích trực tiếp trên `HAL_GPIO_LockPin()` tại Chương 4:** Hàm thực thi đúng chuỗi ghi 4 bước lên `LCKR` (`LCKK=1|pin` → `pin` → `LCKK=1|pin` → đọc `LCKR`) rồi kiểm tra bit `LCKK` (bit 16): nếu bằng `1` thì trả `HAL_OK`, ngược lại trả `HAL_ERROR`. Ngay từ `main.c`, ta luôn kiểm tra kết quả `!= HAL_OK` để chuyển vào `Error_Handler()`:

```c
/* Ví dụ thực tế tại Chương 4: dùng MODIFY_REG, khóa cấu hình PA6 và kiểm tra HAL_OK */
MODIFY_REG(GPIOA->MODER, GPIO_MODER_MODER6_Msk, (0x1UL << GPIO_MODER_MODER6_Pos));

/* Khóa cứng cấu hình PA6 (LED1) sau khi khởi tạo xong để tránh bị ghi đè nhầm tới khi Reset */
HAL_StatusTypeDef st = HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6);
if (st != HAL_OK) {
    /* Xử lý lỗi thực tế trên Kit F4VE: bật sáng LED2 (PA7) báo lỗi và dừng kiểm tra trên Debugger */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);
    Error_Handler();
}
```

> [!TIP] **Nguyên tắc lập trình xuyên suốt với `HAL_StatusTypeDef`:**
> Mọi hàm HAL trả về `HAL_StatusTypeDef` (từ `HAL_RCC_*`, `HAL_GPIO_LockPin` ở Chương 4 đến `HAL_TIM_*`, `HAL_ADC_*`, `HAL_UART_*` ở các chương sau) đều cần kiểm tra `!= HAL_OK`. Với các hàm truyền thông, ta có thể phân nhánh riêng `HAL_BUSY` và `HAL_TIMEOUT` để phát hiện sớm lỗi phần cứng trên Debugger.

**Chống dội phím hai cạnh phi khóa (Two-Edge Non-blocking Debounce):**
Các hàm tạo trễ `HAL_Delay()` và đọc mốc thời gian `HAL_GetTick()` dựa trên bộ định thời lõi **SysTick** *(xem chi tiết ở Chương 5)*. Nếu chỉ chống dội lúc nhấn mà bỏ qua lúc nhả, xung dội khi thả nút có thể tạo ra sự kiện nhấn giả. Thuật toán xác nhận ổn định ở **cả hai cạnh nhấn và nhả** (minh họa trên **Hình 4.23**) phân biệt rạch ròi ba khái niệm: **phát hiện mức** (*level detection*), **phát hiện cạnh** (*edge detection*) và **sự kiện nhấn hợp lệ sau chống dội** (*debounced press event*):

<div align="center">

![Lưu đồ thuật toán chống dội phím hai cạnh phi khóa và phân biệt mức, cạnh, sự kiện](../images/ch04/fig_04_two_edge_debounce_fsm.png)

*Hình 4.23 – Lưu đồ thuật toán chống dội phím hai cạnh phi khóa (`20 ms` cho cả nhấn và nhả) và phân biệt phát hiện mức, phát hiện cạnh với sự kiện sau chống dội.*

</div>

```c
#include <stdbool.h>

typedef enum { BTN_EVT_NONE = 0, BTN_EVT_PRESSED, BTN_EVT_RELEASED } ButtonEvent_t;

typedef struct {
    GPIO_TypeDef *port;
    uint16_t      pin;
    GPIO_PinState active_level;   /* GPIO_PIN_SET cho WK_UP; GPIO_PIN_RESET cho K0/K1 */
    bool          last_raw;       /* Mức đọc ở vòng quét ngay trước đó */
    bool          stable_state;   /* Trạng thái logic đã xác nhận ổn định */
    uint32_t      last_change_ms; /* Thời điểm phát hiện thay đổi mức gần nhất */
} ButtonDeb_t;

ButtonEvent_t Button_Update(ButtonDeb_t *btn, uint32_t debounce_ms) {
    uint32_t now = HAL_GetTick();                         /* Đọc mốc ms từ SysTick (Chương 5) */
    bool raw = (HAL_GPIO_ReadPin(btn->port, btn->pin) == btn->active_level);

    if (raw != btn->last_raw) {
        btn->last_raw       = raw;
        btn->last_change_ms = now;                        /* Đặt lại bộ đếm ổn định cho cả nhấn & nhả */
    }
    if (((now - btn->last_change_ms) >= debounce_ms) && (raw != btn->stable_state)) {
        btn->stable_state = raw;
        return btn->stable_state ? BTN_EVT_PRESSED : BTN_EVT_RELEASED;
    }
    return BTN_EVT_NONE;
}
```

### 4.3.3 Quy trình khởi tạo an toàn và đối chiếu Debugger

Trên các mạch có tải **tích cực thấp (Active-Low)** như LED1 (`D1 – PA6`) và LED2 (`D3 – PA7`) của Kit F4VE, người mới lập trình thường gặp hiện tượng **lóe sáng LED lúc cấp nguồn** (*startup glitch*): ngay khi bật nguồn hoặc Reset, LED tự chớp sáng một nhịp ngắn dù chương trình có chủ ý tắt đèn từ đầu.

- **Nguyên nhân phần cứng:** Ngay sau Reset, toàn bộ thanh ghi chốt ngõ ra `GPIOA->ODR` có giá trị mặc định bằng `0`. Nếu gọi `HAL_GPIO_Init()` chuyển `PA6` sang `Output Push-Pull` **trước**, tầng lái lập tức kéo chân xuống `0 V` làm LED sáng lên ngay. Phải đến câu lệnh tắt LED kế tiếp chân mới lên `3,3 V`, tạo ra một xung sáng giả ngắn giữa hai lệnh.
- **Tác hại thực tế:** Với LED chỉ gây nháy mất thẩm mỹ, nhưng nếu chân GPIO tích cực thấp điều khiển **rơ-le, còi báo, van điện từ, chân kích công suất** hoặc **chân Reset/Chip-Select của IC ngoại vi**, xung giả ngắn này có thể gây đóng cắt nhầm, giật cơ cấu chấp hành hoặc làm treo thiết bị lúc khởi động.
- **Hướng khắc phục:** Ghi sẵn mức nghỉ an toàn (`GPIO_PIN_SET = 3,3 V` cho tải Active-Low) vào `BSRR`/`ODR` **trước** khi gọi `HAL_GPIO_Init()` chuyển chân sang Output. Nhờ đó, ngay thời điểm chuyển sang ngõ ra, chân xuất thẳng mức `3,3 V` mà không đi qua `0 V`.

Trình tự 4 bước khởi tạo an toàn bằng thư viện HAL nhằm triệt tiêu hiện tượng này được minh họa trên Hình 4.24:

<div align="center">

![Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO tránh nháy LED giả lúc cấp nguồn](../images/ch04/fig_04_22_safe_init_4steps.png)

*Hình 4.24 – Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO nhằm triệt tiêu xung nháy LED giả lúc cấp nguồn (Phỏng theo STM32CubeF4 HAL).*

</div>

Bên cạnh trình tự khởi tạo 4 bước ở Hình 4.24, để viết mã sạch và tránh lỗi cấu hình sai chân khi lập trình trên Kit F4VE, người học cần tuân thủ hai quy ước phần cứng và phần mềm then chốt. Thứ nhất, các linh kiện trên board có cực tính khác nhau: hai LED (`D1 – PA6`, `D3 – PA7`) và hai nút nhấn (`K0 – PE4`, `K1 – PE3`) hoạt động theo mức **Active-Low**, còn nút `WK_UP` (`PA0`) theo mức **Active-High**. Thứ hai, trường `.Pin` của HAL nhận **mặt nạ bit `(1U << n)`** (ví dụ `GPIO_PIN_6 = 0x0040`), tuyệt đối không truyền số thứ tự chân (`6`). Hai quy ước này được tổng hợp trực quan trên Hình 4.25:

<div align="center">

![Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit GPIO_PIN_x](../images/ch04/fig_04_23_f4ve_active_logic_pinmask.png)

*Hình 4.25 – Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit `GPIO_PIN_x` trong HAL GPIO (Phỏng theo sơ đồ nguyên lý Kit F4VE và STM32CubeF4 HAL).*

</div>

Đóng gói mức tích cực phần cứng thành các macro gợi nhớ ngữ nghĩa và khởi tạo theo đúng 4 bước:

```c
/* Macro gợi nhớ mức tích cực theo sơ đồ nguyên lý Kit F4VE */
#define LED1_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET) /* D1 (PA6): Active-Low */
#define LED1_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET)
#define LED2_ON()       HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET) /* D3 (PA7): Active-Low */
#define LED2_OFF()      HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_SET)

#define WKUP_PRESSED()  (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET)   /* PA0: Active-High */
#define K0_PRESSED()    (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) /* PE4: Active-Low  */
#define K1_PRESSED()    (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) /* PE3: Active-Low  */

static void LED_Button_Init(void) {
    /* Bước 3a: Khởi tạo mọi thành viên struct về 0 theo quy tắc aggregate initialization của C,
     * tránh các trường chưa gán mang giá trị bất định (không mặc nhiên đặt 0 cho byte padding) */
    GPIO_InitTypeDef gpio = {0};

    __HAL_RCC_GPIOA_CLK_ENABLE();             /* Bước 1: Cấp xung nhịp GPIOA */
    LED1_OFF();                               /* Bước 2: Nạp sẵn ODR6 = 1 trước khi sang Output */

    gpio.Pin   = GPIO_PIN_6;                  /* Bước 3b: Cấu hình PA6 Output Push-Pull, Low speed */
    gpio.Mode  = GPIO_MODE_OUTPUT_PP;
    gpio.Pull  = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    /* Khi tái sử dụng cùng biến gpio cho chân khác chế độ, phải gán lại đầy đủ .Pin/.Mode/.Pull */
    gpio.Pin   = GPIO_PIN_0;                  /* Cấu hình PA0 (WK_UP) Input Pull-Down */
    gpio.Mode  = GPIO_MODE_INPUT;
    gpio.Pull  = GPIO_PULLDOWN;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);
}
```

Đặt điểm dừng sau `LED_Button_Init();` trên **Keil MDK (*System Viewer / Watch*)** hoặc **STM32CubeIDE (*SFRs / Live Expressions*)** để xác minh: `RCC->AHB1ENR[0] = 1`, `GPIOA->MODER[13:12] = 01`, `MODER[1:0] = 00`, `PUPDR[1:0] = 10` và `ODR[6] = 1`.

---

## 4.4 Tra cứu nhanh API, Macro và Chẩn đoán lỗi HAL GPIO

### 4.4.1 Tra cứu cấu trúc `GPIO_InitTypeDef`, hàm API và Macro HAL GPIO

| Trường `GPIO_InitTypeDef` | Khối (`①–④`) | Thanh ghi đích | Giá trị thường dùng | Lưu ý kỹ thuật |
| :--- | :-: | :--- | :--- | :--- |
| `.Pin` | **①–④** | Mặt nạ vị trí bit | `GPIO_PIN_0` … `GPIO_PIN_15`, `GPIO_PIN_All` | `GPIO_PIN_6 = (1U << 6) = 0x0040`, **không phải số 6** |
| `.Mode` | **①, ②** | `MODER`, `OTYPER` (+ `EXTI`) | `INPUT`, `OUTPUT_PP`, `OUTPUT_OD`, `AF_PP/OD`, `ANALOG`, `IT_*` | `IT_*` cần bật thêm NVIC (Ch. 6); Open-Drain cần trở kéo lên |
| `.Pull` | **④** | `PUPDR` | `GPIO_NOPULL`, `GPIO_PULLUP`, `GPIO_PULLDOWN` | F4VE: `WK_UP` = `PULLDOWN`; `K0`/`K1` = `PULLUP`; LED = `NOPULL` |
| `.Speed` | **②** | `OSPEEDR` | `GPIO_SPEED_FREQ_LOW`, `_MEDIUM`, `_HIGH`, `_VERY_HIGH` | LED/nút nhấn chọn `LOW` để giảm EMI và dòng đỉnh |
| `.Alternate` | **①** | `AFR[0]` / `AFR[1]` | `GPIO_AF7_USART1`, `GPIO_AF2_TIM3`, … | Chỉ có hiệu lực với `AF_PP`/`AF_OD`; tra Bảng 4.8 |

*Bảng 4.9 – Năm trường cấu hình của cấu trúc `GPIO_InitTypeDef` gắn với 4 khối chức năng.*

| Hàm API HAL GPIO | Khối (`①–④`) | Chức năng chính | Thanh ghi tương đương | Lưu ý / Sai sót dễ gặp |
| :--- | :-: | :--- | :--- | :--- |
| `HAL_GPIO_Init(GPIOx, &init)` | **①–④** | Cấu hình 1 hoặc nhiều chân | `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFR` | Bật clock trước; luôn khai báo `init = {0};` |
| `HAL_GPIO_DeInit(GPIOx, pin)` | **①–④** | Đưa chân về mặc định Reset | Xóa bit cấu hình về Input Floating | Không tự tắt clock trên `RCC->AHB1ENR` |
| `HAL_GPIO_WritePin(GPIOx, pin, st)` | **②** | Xuất mức `SET` / `RESET` | Ghi đơn lẻ `GPIOx->BSRR` | LED Kit F4VE là Active-Low (`RESET` = sáng) |
| `HAL_GPIO_ReadPin(GPIOx, pin)` | **③** | Đọc mức logic tại chân | `(GPIOx->IDR & pin) != 0` | Chỉ truyền **một** chân mỗi lần đọc |
| `HAL_GPIO_TogglePin(GPIOx, pin)` | **②** | Đảo trạng thái ngõ ra | Đọc `ODR` rồi ghi `BSRR` | Không mặc định nguyên tử nếu nhiều ngữ cảnh đảo cùng 1 chân |
| `HAL_GPIO_LockPin(GPIOx, pin)` | **①–④** | Khóa cấu hình tới Reset | Chuỗi khóa `LCKK` trên `LCKR` | Không khóa đọc/ghi dữ liệu `IDR`/`ODR`/`BSRR` |
| `HAL_GPIO_EXTI_IRQHandler(pin)` | — | Xóa cờ EXTI & gọi Callback | Ghi `1` xóa `EXTI->PR` | Đặt trong `EXTIx_IRQHandler()` (xem Chương 6) |
| `HAL_GPIO_EXTI_Callback(pin)` | — | Hàm `__weak` xử lý ngắt | Mã người dùng trong ISR | Không gọi `HAL_Delay()` bên trong Callback |

*Bảng 4.10 – Bảng tra cứu gọn các hàm API HAL GPIO gắn với 4 khối chức năng.*

| Macro / Kiểu chuẩn HAL & CMSIS | Vai trò | Ví dụ sử dụng |
| :--- | :--- | :--- |
| `SET_BIT` / `CLEAR_BIT` / `READ_BIT(REG, MASK)` | Đặt, xóa hoặc đọc bit thanh ghi theo mặt nạ | `SET_BIT(RCC->AHB1ENR, RCC_AHB1ENR_GPIOAEN);` |
| `MODIFY_REG(REG, CLEAR_MSK, SET_MSK)` | Xóa trường bit cũ rồi ghi giá trị mới theo mặt nạ | `MODIFY_REG(GPIOA->MODER, 3UL << 12, 1UL << 12);` |
| `HAL_StatusTypeDef` (`OK`, `ERROR`, `BUSY`, `TIMEOUT`) | Kiểu trả về chuẩn kiểm tra kết quả thực thi của hàm HAL | `if (HAL_GPIO_LockPin(GPIOA, GPIO_PIN_6) != HAL_OK) { ... }` |
| `assert_param(expr)` (`IS_GPIO_PIN`, `IS_GPIO_MODE`) | Kiểm tra hợp lệ tham số đầu vào khi bật `USE_FULL_ASSERT` | `assert_param(IS_GPIO_PIN(GPIO_Pin));` |
| `__HAL_RCC_GPIOx_CLK_ENABLE()` / `_DISABLE()` | Bật (kèm đồng bộ bus) hoặc tắt clock cổng AHB1 (`x = A..E`) | `__HAL_RCC_GPIOA_CLK_ENABLE();` |
| `__HAL_RCC_GPIOx_IS_CLK_ENABLED()` | Kiểm tra bit cấp xung nhịp trong `RCC->AHB1ENR` | `if (!__HAL_RCC_GPIOA_IS_CLK_ENABLED()) { ... }` |
| `GPIO_PIN_0` … `GPIO_PIN_15`, `GPIO_PIN_All` | Mặt nạ bit 16-bit chọn từng chân hoặc cả cổng | `GPIO_PIN_6 \| GPIO_PIN_7` |
| `GPIO_PIN_SET`, `GPIO_PIN_RESET` | Hai hằng kiểu `GPIO_PinState` (mức `3,3 V` và `0 V`) | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_SET);` |

*Bảng 4.11 – Hệ thống Macro mặt nạ bit, kiểu kiểm tra trả về và Macro HAL GPIO dùng xuyên suốt giáo trình.*

### 4.4.2 Chẩn đoán 12 lỗi thường gặp khi lập trình GPIO

| STT | Hiện tượng quan sát | Phân loại & Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | Chân không đổi mức dù lệnh chạy | *Cấu hình:* Chưa bật clock cho cổng GPIO | Xem `RCC->AHB1ENR`; gọi `__HAL_RCC_GPIOx_CLK_ENABLE()` trước `HAL_GPIO_Init()` |
| 2 | LED lóe sáng một nhịp lúc cấp nguồn | *Phần mềm:* `ODR` sau Reset = `0` (mức sáng LED Active-Low) khi chuyển sang Output | Gọi `HAL_GPIO_WritePin(..., GPIO_PIN_SET)` **trước** `HAL_GPIO_Init()` |
| 3 | Chế độ chân hoạt động thất thường | *Phần mềm:* Các thành viên chưa gán của `GPIO_InitTypeDef` mang giá trị bất định | Luôn khai báo `GPIO_InitTypeDef gpio = {0};` và gán lại đầy đủ khi tái sử dụng |
| 4 | LED bật/tắt ngược ý đồ | *Phần cứng/Logic:* Nhầm cực tính Active-Low của LED `D1`/`D3` | Dùng macro ngữ nghĩa `LED1_ON()` / `LED1_OFF()` theo sơ đồ Kit F4VE |
| 5 | Nút nhấn đọc ngược hoặc nhảy loạn | *Cấu hình:* Nhầm cực tính `WK_UP` với `K0`/`K1`, hoặc để Input Floating | Kiểm tra `PUPDR` và `IDR`; chọn `PULLDOWN` cho `PA0`, `PULLUP` cho `PE3`/`PE4` |
| 6 | Không tác dụng đúng chân, lại ảnh hưởng chân khác | *Phần mềm:* Truyền số chân (`6`) thay cho mặt nạ `GPIO_PIN_6` (`0x0040`) | Xem `MODER` thấy `MODER1`/`MODER2` đổi thay vì `MODER6`; luôn dùng `GPIO_PIN_x` |
| 7 | ST-Link mất kết nối nạp sau khi nạp code | *Cấu hình:* Cấu hình nhầm chân `PA13` (`SWDIO`) hoặc `PA14` (`SWCLK`) | Chọn *SYS → Debug = Serial Wire*; giữ nút Reset khi bấm Connect/Erase |
| 8 | Chọn `GPIO_MODE_IT_FALLING` nhưng không vào ngắt | *Cấu hình:* Chưa bật kênh ngắt tương ứng trong NVIC | Bổ sung `HAL_NVIC_SetPriority()` và `HAL_NVIC_EnableIRQ()` (Chương 6) |
| 9 | Nhấn hoặc nhả 1 lần nhưng bộ đếm tăng nhiều lần | *Phần cứng/Phần mềm:* Dội tiếp điểm cơ khí (`5–20 ms`, đo bằng Oscilloscope ở Lab 04B) | Áp dụng thuật toán chống dội **hai cạnh** phi khóa (Mục 4.3.2) |
| 10 | Chân cấu hình Output nhưng không ra tín hiệu | *Xung đột phần cứng:* Chân đang bị ngoại vi khác (AF) hoặc linh kiện onboard chiếm quyền | Kiểm tra `MODER`/`AFR` và Bảng xung đột chân Kit F4VE ở Chương 00 |
| 11 | Không đo thấy tín hiệu trên header mở rộng | *Phần cứng/Đo kiểm:* Dùng nhầm chân không có trên gói LQFP100 (`PF`, `PG`, `PI`) hoặc sai cổng | Đối chiếu sơ đồ chân Kit F4VE (chỉ có 82 chân I/O trên `PA–PE`, `PH0/PH1`) |
| 12 | Gọi `HAL_GPIO_ReadPin()` cho nhiều nút cùng lúc trả sai | *Phần mềm:* Truyền mặt nạ nhiều chân (`GPIO_PIN_3 \| GPIO_PIN_4`) vào `HAL_GPIO_ReadPin()` | `HAL_GPIO_ReadPin()` chỉ đọc **một** chân mỗi lần; đọc từng chân hoặc đọc trực tiếp `GPIOE->IDR` |

*Bảng 4.12 – Danh mục chẩn đoán 12 lỗi phổ biến (phân rõ lỗi phần mềm, cấu hình, phần cứng và đo kiểm) khi lập trình GPIO.*

---

## 4.5 Ứng dụng tổng hợp điều khiển GPIO

Để chuyển từ mức biết cấu hình một chân riêng lẻ sang **xây dựng một chương trình điều khiển số hoàn chỉnh**, ta thiết kế hệ thống đa mô-đun chạy phi khóa trên Kit F4VE gồm: đọc 3 nút nhấn chống dội hai cạnh (`WK_UP` trên `PA0`, `K0` trên `PE4`, `K1` trên `PE3`), **Máy trạng thái hữu hạn 4 chế độ (`MODE_0` đến `MODE_3`)**, điều khiển tuần tự 2 LED (`D1 – PA6`, `D3 – PA7`), bộ đếm tăng/giảm và giao diện mở rộng hiển thị.

### 4.5.1 Kiến trúc đa mô-đun và Máy trạng thái 4 chế độ (FSM)

Thay vì viết dồn toàn bộ logic vào một hàm, chương trình được tổ chức tách lớp rõ ràng thành các mô-đun `button.h/.c`, `led.h/.c`, `counter.h/.c`, `display.h/.c` và điều phối trong `main.c` như minh họa trên **Hình 4.26**:

<div align="center">

![Kiến trúc phần mềm đa mô-đun không chặn và máy trạng thái 4 chế độ điều khiển LED và bộ đếm](../images/ch04/fig_04_app_fsm_architecture.png)

*Hình 4.26 – Kiến trúc phần mềm đa mô-đun không chặn và sơ đồ Máy trạng thái 4 chế độ (`MODE_0` đến `MODE_3`) điều khiển tuần tự LED và bộ đếm tăng/giảm trên Kit F4VE.*

</div>

| Trạng thái FSM | Chức năng điều khiển | Tác động của nút nhấn (`WK_UP`, `K0`, `K1`) |
|:---:|:---|:---|
| **`MODE_0`** | **Điều khiển LED tuần tự 4 bước:** `D1 sáng` → `D3 sáng` → `Cả 2 sáng` → `Cả 2 tắt` (chu kỳ `400 ms`/bước) | Nhấn `WK_UP` chuyển sang `MODE_1` |
| **`MODE_1`** | **Nhấp nháy xen kẽ** `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_2` |
| **`MODE_2`** | **Nhấp nháy đồng thời** cả `D1` và `D3` mỗi `400 ms` | Nhấn `WK_UP` chuyển sang `MODE_3` |
| **`MODE_3`** | **Bộ đếm tăng/giảm (`0..99`):** hiển thị 2 bit thấp lên `D1`/`D3` (và qua `App_UpdateDisplay()`) | `K0` (`PE4`): tăng `+1`; `K1` (`PE3`): giảm `-1`; `WK_UP` quay về `MODE_0` |

*Bảng 4.13 – Bảng chuyển trạng thái của máy trạng thái 4 chế độ trong ứng dụng điều khiển GPIO tổng hợp.*

### 4.5.2 Triển khai chương trình điều khiển không chặn trên Kit F4VE

Khung triển khai hoàn chỉnh dưới đây sử dụng hàm `Button_Update()` chống dội hai cạnh ở Mục 4.3.2, bảo đảm không hàm nào chứa vòng lặp chờ chặn CPU:

```c
typedef enum { MODE_0_SEQ = 0, MODE_1_ALT, MODE_2_SYNC, MODE_3_COUNTER } AppMode_t;

static ButtonDeb_t g_btn_wkup = { GPIOA, GPIO_PIN_0, GPIO_PIN_SET,   false, false, 0U };
static ButtonDeb_t g_btn_k0   = { GPIOE, GPIO_PIN_4, GPIO_PIN_RESET, false, false, 0U };
static ButtonDeb_t g_btn_k1   = { GPIOE, GPIO_PIN_3, GPIO_PIN_RESET, false, false, 0U };

static AppMode_t   g_mode     = MODE_0_SEQ;
static uint8_t     g_seq_step = 0U;
static uint32_t    g_led_tick = 0U;
static uint8_t     g_counter  = 0U;         /* Giá trị bộ đếm 0..99 (quan sát trên Watch/Display) */
static bool        g_disp_dirty = true;     /* Chỉ cập nhật hiển thị khi trạng thái/đếm thay đổi */

void App_Init(void) {
    LED1_OFF();
    LED2_OFF();
    g_mode       = MODE_0_SEQ;
    g_seq_step   = 0U;
    g_counter    = 0U;
    g_led_tick   = HAL_GetTick();
    g_disp_dirty = true;
}

void App_ProcessButton(void) {
    /* 1. WK_UP (PA0): Chuyển vòng tròn 4 chế độ khi có sự kiện nhấn sau chống dội hai cạnh */
    if (Button_Update(&g_btn_wkup, 20U) == BTN_EVT_PRESSED) {
        g_mode       = (AppMode_t)((g_mode + 1U) % 4U);
        g_seq_step   = 0U;
        g_led_tick   = HAL_GetTick();
        g_disp_dirty = true;
    }
    /* 2. K0 (PE4) & K1 (PE3): Tăng / giảm bộ đếm khi đang ở MODE_3 */
    if (g_mode == MODE_3_COUNTER) {
        if ((Button_Update(&g_btn_k0, 20U) == BTN_EVT_PRESSED) && (g_counter < 99U)) {
            g_counter++;
            g_disp_dirty = true;
        }
        if ((Button_Update(&g_btn_k1, 20U) == BTN_EVT_PRESSED) && (g_counter > 0U)) {
            g_counter--;
            g_disp_dirty = true;
        }
    } else {
        (void)Button_Update(&g_btn_k0, 20U);
        (void)Button_Update(&g_btn_k1, 20U);
    }
}

void App_UpdateLed(void) {
    uint32_t now = HAL_GetTick();
    if (g_mode == MODE_3_COUNTER) {
        /* Hiển thị 2 bit thấp của bộ đếm ngay trên LED1 (bit 0) và LED2 (bit 1) của Kit F4VE */
        (g_counter & 0x01U) ? LED1_ON() : LED1_OFF();
        (g_counter & 0x02U) ? LED2_ON() : LED2_OFF();
        return;
    }
    if ((now - g_led_tick) < 400U) { return; }
    g_led_tick = now;

    if (g_mode == MODE_0_SEQ) {
        g_seq_step = (uint8_t)((g_seq_step + 1U) % 4U);
        switch (g_seq_step) {
            case 0U: LED1_ON();  LED2_OFF(); break;
            case 1U: LED1_OFF(); LED2_ON();  break;
            case 2U: LED1_ON();  LED2_ON();  break;
            default: LED1_OFF(); LED2_OFF(); break;
        }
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

void App_UpdateDisplay(void) {
    if (!g_disp_dirty) { return; }
    g_disp_dirty = false;
    /* Mức cốt lõi: quan sát g_mode và g_counter trên Live Expressions / Watch của Debugger.
     * Mức mở rộng: gọi Display_ShowNumber(g_counter) khi có gắn module LED 7 đoạn hoặc LCD 16x2. */
}

/* Luồng vòng lặp chính trong main.c:
 *   App_Init();
 *   while (1) {
 *       App_ProcessButton();
 *       App_UpdateLed();
 *       App_UpdateDisplay();
 *   }
 */
```

### 4.5.3 Hướng mở rộng *(Chuyển tiếp sang học phần Ghép nối ngoại vi)*

Ứng dụng bộ đếm ở Mục 4.5.2 có hai mức triển khai rõ ràng:
- **Mức cốt lõi (chỉ cần Kit F4VE):** Lưu bộ đếm `g_counter` trên RAM, hiển thị nhị phân 2 bit thấp lên LED `D1`/`D3` và kiểm chứng trực tiếp trên cửa sổ *Watch / Live Expressions* của Debugger.
- **Mức ứng dụng mở rộng (khi có phần cứng ngoài):** Đưa `g_counter` ra **LED 7 đoạn** hoặc **màn hình LCD 16×2 (HD44780 4-bit)** như một bài tập điều khiển song song nhiều chân GPIO. Vì Kit F4VE không hàn sẵn hai linh kiện này, trước khi đấu dây và viết mã trong `display.c`, sinh viên **bắt buộc lập bảng đặc tả chân thực tế** (không tự suy đoán chân cố định) và đối chiếu tránh xung đột với Bảng xung đột chân ở Chương 00:

| Thiết bị hiển thị mở rộng | Các thông số phần cứng bắt buộc xác định trước khi lập trình | Tài liệu triển khai chi tiết |
|:---|:---|:---|
| **LED 7 đoạn đa chữ số** | Loại LED (Anode chung hay Cathode chung), 7 chân đoạn `a–g`, các chân chọn `digit`, giá trị điện trở hạn dòng, số chữ số và tần số quét làm tươi (tránh nhấp nháy). | Học phần Ghép nối ngoại vi *(không bắt buộc ở Chương 4)* |
| **Màn hình LCD 16×2 (4-bit)** | IC điều khiển tương thích HD44780, chân `RS`, `E`, `D4–D7`, nối `RW` xuống `GND` (chỉ ghi), nguồn cấp `5 V`, biến trở chỉnh tương phản `VO` và kiểm tra ngưỡng nhận mức logic `3,3 V`. | Học phần Ghép nối ngoại vi *(không bắt buộc ở Chương 4)* |

*Bảng 4.14 – Bảng yêu cầu xác định thông số phần cứng khi mở rộng hiển thị bộ đếm GPIO *(không bắt buộc trong Chương 4; mã nguồn và sơ đồ ghép nối chi tiết thuộc học phần Ghép nối ngoại vi).**

### 4.5.4 Đối chiếu ba cấp độ lập trình điều khiển LED (`PA6`)

Để tổng kết xuyên suốt triết lý đi từ phần cứng lên phần mềm, bảng dưới đây đối chiếu cùng thao tác bật/tắt LED1 (`PA6`, Active-Low) theo 3 cấp độ: truy cập địa chỉ tuyệt đối, dùng cấu trúc chuẩn **CMSIS-Device** (`stm32f407xx.h`), và dùng thư viện **STM32Cube HAL**:

| Cấp độ lập trình | Mã nguồn tiêu biểu (bật sáng LED1 `PA6` = mức `0`) | Đặc điểm & Mối liên hệ phần cứng |
|:---|:---|:---|
| **1. Bare-metal (địa chỉ thô)** | `*(volatile uint32_t *)0x40020018UL = (1UL << 22);` | Ghi trực tiếp xuống địa chỉ `GPIOA_BSRR` (`0x4002 0018`); dễ sai địa chỉ nếu viết tay nhiều thanh ghi. |
| **2. Bare-metal dùng CMSIS-Device** | `GPIOA->BSRR = (1UL << 22);` | Vẫn là lập trình trực tiếp trên thanh ghi (1 lệnh `STR`), nhưng tên thanh ghi và địa chỉ được chuẩn hóa bởi `stm32f407xx.h`. |
| **3. Thư viện STM32Cube HAL** | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);` | Gọi hàm bọc kiểm tra `assert_param()` rồi bên trong vẫn thực thi đúng `GPIOx->BSRR = (uint32_t)GPIO_Pin << 16U;`. |

*Bảng 4.15 – So sánh ba cấp độ lập trình cùng một thao tác điều khiển LED1 (`PA6`) trên Kit F4VE.*

---

> [!TIP] **Bài tập phân tích tầng trừu tượng (bắt buộc cho Cụm Chương 3–4):**
> So sánh cùng bài toán bật/tắt LED1 (`PA6`) theo ba cách ở Bảng trên: **(1) ghi trực tiếp địa chỉ thanh ghi**, **(2) gọi hàm `LED_On()` trong thư viện tự viết dựa trên CMSIS-Device**, và **(3) gọi `HAL_GPIO_WritePin()`**. Hãy chỉ rõ **sự khác nhau ở tầng trừu tượng** (ai quản lý địa chỉ phần cứng, ai kiểm tra tham số đầu vào, tính khả chuyển giữa các dòng chip và khả năng truy ngược xuống thanh ghi khi gỡ lỗi), thay vì chỉ chép lại ba đoạn cú pháp khác nhau.

---

## 4.6 Tổng kết chương, Câu hỏi vấn đáp và Bài tập phân tầng

### 4.6.1 Tóm tắt kiến thức cốt lõi và kết nối sang Chương 5

1. **4 khối chức năng cốt lõi (Hình 4.2):** Khối ① Chọn chế độ (`MODER`, `AFR`), Khối ② Ngõ ra (`ODR`, `BSRR`, `OTYPER`, `OSPEEDR`), Khối ③ Ngõ vào (Schmitt Trigger, `IDR`) và Khối ④ Kéo nội (`PUPDR`).
2. **Phân biệt mức điện áp – mức logic – cực tính tác động:** `3,3 V / 0 V` là điện áp vật lý; `1 / 0` trong `ODR`/`IDR` là mức logic; `Active-High / Active-Low` là quy ước tác động của tải hoặc nút nhấn (không đồng nhất Active-Low với Open-Drain).
3. **Tầng lái ngõ ra & giới hạn dòng:** Push-Pull chủ động cấp/rút dòng; Open-Drain chỉ kéo `0 V`, cần trở kéo lên ngoài (chỉ kéo `5 V` trên chân `FT` đúng điều kiện Datasheet). Dòng `25 mA`/chân là giới hạn tuyệt đối; dòng tiêu chuẩn cỡ `±8 mA`, tổng dòng chip `120 mA`. `OSPEEDR` chỉnh độ dốc sườn chứ không chỉnh tốc độ baud hay tần số dữ liệu.
4. **Trạng thái sau Reset & 10 thanh ghi CMSIS:** 5 chân gỡ lỗi (`PA13/14/15`, `PB3/4`) mang giá trị khác `0` sau Reset; các chân còn lại mặc định Input Floating. Luôn bật `RCC->AHB1ENR` [RM0090 Rev 21, Mục 7.3.10] trước khi truy cập thanh ghi GPIO.
5. **Thao tác `BSRR` & khởi tạo an toàn:** Ghi `BSRR` tránh chu trình Read-Modify-Write của `ODR` giữa các chân độc lập (không hỗ trợ Toggle trực tiếp). Luôn nạp sẵn mức tắt trước khi chuyển `PA6`/`PA7` sang Output và khởi tạo `GPIO_InitTypeDef = {0}`.
6. **Phát hiện sự kiện & Điều khiển tuần tự phi khóa:** Phân biệt đọc mức với phát hiện sự kiện sau chống dội hai cạnh; tổ chức ứng dụng đa mô-đun theo máy trạng thái (FSM) tránh dùng vòng lặp `delay` chặn CPU.

> [!TIP] **Câu hỏi dẫn nhập sang Chương 5 (Bộ định thời SysTick):**
> Ở Chương 4, ta đã thấy vòng lặp `delay_approx()` làm khóa cứng CPU và không chính xác thời gian; các ví dụ phi khóa phải mượn tạm `HAL_GetTick()`. Vậy **làm thế nào vi điều khiển tự tạo được mốc thời gian chính xác `1 ms` chạy nền để vừa chớp LED theo chu kỳ, vừa liên tục đọc nút nhấn, cập nhật bộ đếm và xử lý nhiều tác vụ cùng lúc mà không chặn CPU?** Chương 5 (*Bộ định thời System Tick Timer – SysTick*) sẽ giải quyết trọn vẹn bài toán này từ cấp thanh ghi lõi Cortex-M4 đến thư viện HAL.

### 4.6.2 Câu hỏi ôn tập và vấn đáp chấm bài

1. **Câu 1 (Khối ②):** Phân biệt Push-Pull và Open-Drain về cấu tạo transistor. Khi nào một chân Open-Drain trên STM32F407 mới được nối điện trở kéo lên nguồn `5 V`?
2. **Câu 2 (Khối ③ & ④):** Trạng thái thả nổi (Floating) là gì? Trên Kit F4VE, vì sao nút `WK_UP` (`PA0`) cần `Pull-down` còn nút `K0`/`K1` (`PE4`/`PE3`) cần `Pull-up`?
3. **Câu 3 (Khởi tạo an toàn & `BSRR`):** Vì sao khi cấu hình `PA6` làm Output điều khiển LED Active-Low cần nạp sẵn mức `HIGH` trước khi ghi `MODER`? Vì sao `GPIOA->BSRR = (1UL << 6)` tránh được lỗi mất cập nhật so với `GPIOA->ODR |= (1UL << 6)`?
4. **Câu 4 (`IDR` vs `ODR` & `OSPEEDR`):** Phân biệt `IDR` và `ODR`; trong trường hợp chân Output, vì sao giá trị đọc từ `IDR` vẫn có thể khác `ODR`? Vì sao `OSPEEDR` không phải là thanh ghi thiết lập tốc độ Baud của UART hay tần số SPI?
5. **Câu 5 (Khối ① – `AFR`):** Để cấu hình chân `PB10` làm `I2C2_SCL` (mã `AF4`), ta ghi vào thanh ghi nào (`AFR[0]` hay `AFR[1]`), dải bit nào và giá trị bao nhiêu?
6. **Câu 6 (Trạng thái sau Reset):** Tại sao ngay sau Reset chưa chạy dòng lệnh nào, `GPIOA->MODER` đã có giá trị `0xA800 0000` và `GPIOB->MODER` có giá trị `0x0000 0280`?
7. **Câu 7 (HAL ↔ Debugger):** Nếu truyền nhầm `gpio.Pin = 6;` thay vì `GPIO_PIN_6`, giá trị `GPIOA->MODER` trên Debugger sẽ đổi ở những chân nào?
8. **Câu 8 (Tính toán thanh ghi dạng Hex):** Giả sử sau Reset (`GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OTYPER = 0x0000 0000`), ta cấu hình đồng thời **`PA6`** làm ngõ ra Push-Pull không kéo và **`PA0`** làm ngõ vào có trở kéo xuống (`Pull-down`), giữ nguyên các chân còn lại. Tính chính xác giá trị Hex của `GPIOA->MODER`, `GPIOA->OTYPER` và `GPIOA->PUPDR`.
9. **Câu 9 (Chống dội & sự kiện):** Phân biệt phát hiện mức nhấn (*level*), phát hiện cạnh (*edge*) và phát hiện một sự kiện nhấn đã chống dội hai cạnh (*debounced event*).
10. **Câu 10 (Thiết kế ứng dụng FSM):** Vì sao một chương trình vừa điều khiển chuỗi LED vừa đọc 3 nút nhấn không nên dùng vòng lặp `delay` dài? Trình bày kiến trúc máy trạng thái đa mô-đun ở Mục 4.5.

> [!TIP] **Gợi ý trả lời nhanh (đối chiếu khi tự học và vấn đáp):**
> 1. Push-Pull có cả P-MOS và N-MOS; Open-Drain chỉ dùng N-MOS kéo `0 V`. Chỉ kéo lên `5 V` trên chân **FT** đáp ứng đúng *Absolute Maximum Ratings* của Datasheet DS8626 và tắt trở kéo nội.
> 2. Floating là ngõ vào hở không có mức áp xác định nên dễ bắt nhiễu. `WK_UP` nhấn nối `3,3 V` (Active-High) nên cần `Pull-down`; `K0`/`K1` nhấn nối GND (Active-Low) nên cần `Pull-up`.
> 3. Vì `ODR` sau Reset bằng `0` nên chuyển sang Output trước sẽ làm LED Active-Low lóe sáng giả. `ODR |=` thực hiện 3 bước Read-Modify-Write có nguy cơ ghi đè cập nhật của ISR xen giữa; `BSRR` ghi đơn lẻ `STR` độc lập từng chân.
> 4. `ODR` lưu giá trị chốt CPU ghi ra, còn `IDR` đo mức điện áp thực tại chân (có thể khác `ODR` nếu chân bị chạm tải hoặc mạch ngoài kéo ghì ở Open-Drain). `OSPEEDR` chỉ chỉnh độ dốc sườn chuyển mạch điện học, không chỉnh tần số clock ngoại vi.
> 5. Chân `10 ≥ 8` nằm ở `GPIOB->AFR[1]` (`AFRH`), dải bit `[11:8]`, nạp `0x4` (`0100b`).
> 6. Vì 5 chân `PA13/14/15` và `PB3/4` mặc định gán chế độ `AF0` cho mạch nạp và gỡ lỗi JTAG/SWD (Bảng 4.5).
> 7. `6 = 0b0110` bật bit 1 và bit 2 nên `MODER1 [3:2]` (`PA1`) và `MODER2 [5:4]` (`PA2`) bị đổi, trong khi `MODER6 [13:12]` (`PA6`) giữ nguyên `00`.
> 8. `GPIOA->MODER = 0xA800 1000`; `GPIOA->OTYPER = 0x0000 0000`; `GPIOA->PUPDR = 0x6400 0002`.
> 9. Phát hiện mức giữ `1` suốt lúc đè nút; phát hiện cạnh bắt mọi lần đổi mức kể cả xung dội; sự kiện sau chống dội hai cạnh chỉ phát đúng 1 lần khi trạng thái ổn định trọn `20 ms`.
> 10. Delay dài khóa CPU làm bỏ sót thao tác nhấn nút; tách thành các mô-đun (`button`, `led`, `counter`, `display`) điều phối phi khóa bằng FSM và `HAL_GetTick()`.

### 4.6.3 Bài tập khảo sát Debugger và Lập trình phân tầng (`Q4.1–Q4.14`)

#### Phần A – Năm bài khảo sát thanh ghi cốt lõi trên Debugger (Keil MDK: *Watch, System Viewer* | STM32CubeIDE: *Live Expressions, SFRs*)

| Bài | Khối quan sát | Thiết lập & Thao tác thực hiện | Giá trị mong đợi (RM0090 Rev 21) & Câu hỏi giải thích |
| :-: | :-: | :--- | :--- |
| **Q4.1** | **①, ②, ④** | Đặt breakpoint ngay dòng đầu `main()` trước khi khởi tạo GPIO; mở *System Viewer / SFRs* đọc `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->OSPEEDR`, `GPIOB->MODER`, `GPIOC->MODER`. | `GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OSPEEDR = 0x0C00 0000`; `GPIOB->MODER = 0x0000 0280`; `GPIOC->MODER = 0x0000 0000` *(đối chiếu theo đúng điều kiện Reset của chip và toolchain đang dùng)*. *Giải thích:* Vì sao `PA13–PA15`, `PB3–PB4` có giá trị khác `0`? |
| **Q4.2** | **②** | Trên ví dụ Mục 4.1.4, chạy từng bước (Step Over) lệnh `GPIOA->BSRR = (1UL << 22);` rồi `GPIOA->BSRR = (1UL << 6);`; quan sát `ODR[6]`, `IDR[6]`, `BSRR` và LED D1. | `ODR[6]` và `IDR[6]` đổi `1 → 0 → 1`; LED D1 sáng rồi tắt (Active-Low). Ô `BSRR` luôn đọc ra `0` vì là thanh ghi chỉ ghi. |
| **Q4.3** | **②** | Mở cửa sổ **Disassembly** so sánh mã máy sinh ra cho `GPIOA->ODR \|= (1UL << 6);` và `GPIOA->BSRR = (1UL << 6);`. | `ODR \|=` sinh 3 lệnh (`LDR`, `ORR`, `STR`); `BSRR =` chỉ sinh 1 lệnh ghi (`STR`). *Giải thích:* Điều này ảnh hưởng thế nào khi có ngắt xen ngang? |
| **Q4.4** | **③, ④** | Cấu hình `PA0` (`WK_UP`, Active-High) làm Input; đọc `GPIOA->IDR[0]` khi thả và khi nhấn, rồi đổi `PUPDR0` giữa `10` (Pull-down) và `00` (No pull). | Có Pull-down: thả = `0`, nhấn = `1`. Không kéo (`00`): khi thả, bit `IDR[0]` có thể trôi bất định (Floating). |
| **Q4.5** | **①–④** | Đặt breakpoint tại `HAL_GPIO_Init(GPIOA, &gpio)` cho `PA6` (`OUTPUT_PP`, `NOPULL`, `LOW`), dùng **Step Into** ghi lại `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` trước và sau khi hàm chạy. | `MODER[13:12]` chuyển sang `01`; `OTYPER[6] = 0`; `OSPEEDR[13:12] = 00`; `PUPDR[13:12] = 00`. Đối chiếu trực tiếp với đoạn mã Bare-metal ở Mục 4.2.1. |

*Bảng 4.16 – Năm bài thực hành khảo sát thanh ghi GPIO cốt lõi trên Debugger (`Q4.1–Q4.5`).*

#### Phần B – Chín bài thực hành đo kiểm tín hiệu và ứng dụng GPIO mở rộng (`Q4.6–Q4.14`)

| Bài | Nội dung thực hành & Kiểm chứng | Kỹ năng rèn luyện |
| :-: | :--- | :--- |
| **Q4.6** | Cấu hình đồng thời `PA6` Push-Pull (`OTYPER6 = 0`) và `PA7` Open-Drain (`OTYPER7 = 1`); so sánh mức áp ra khi ghi `0` và `1` (lưu ý LED D3 nối lên `3,3 V` qua trở `1 kΩ`). | `MODER`, `OTYPER` |
| **Q4.7** | Đảo chân `PA6` ở tần số cao và thay đổi `OSPEEDR` giữa `Low` và `Very High`; đo so sánh thời gian sườn lên/xuống bằng **Oscilloscope** *(nếu chỉ có Logic Analyzer, chỉ dùng để xem dạng xung logic, không đo độ dốc analog)*. | Đặc tính sườn `OSPEEDR` |
| **Q4.8** | Cấu hình đồng thời `PA0` (Pull-down), `PE3` và `PE4` (Pull-up); kiểm chứng bảng trạng thái `GPIOA->IDR[0]` và `GPIOE->IDR[4:3]` trên SFRs khi nhấn/nhả từng nút. | `IDR`, `PUPDR`, cực tính |
| **Q4.9** | Viết thí nghiệm mô phỏng lỗi Read-Modify-Write của `ODR \|=` so với `BSRR =` khi hai hàm cùng thao tác `PA6` và `PA7`. | Tránh Race Condition |
| **Q4.10** | Thử gán nhầm `gpio.Pin = 6;` trước `HAL_GPIO_Init()`, dự đoán rồi kiểm chứng bằng Debugger các bit `MODER` bị thay đổi (`PA1`, `PA2` thay vì `PA6`). | Mặt nạ bit `GPIO_PIN_x` |
| **Q4.11** | Cài đặt thuật toán chống dội **hai cạnh** phi khóa (Mục 4.3.2) cho `WK_UP`, đo kiểm dạng sóng nút nhấn và chứng minh không phát sự kiện giả khi nhả nút. | Chống dội hai cạnh |
| **Q4.12** | Lập trình điều khiển tuần tự 4 bước trên 2 LED `D1`/`D3` (bảng trạng thái + lưu đồ) không dùng vòng lặp `delay` chặn CPU. | Điều khiển tuần tự |
| **Q4.13** | Triển khai đầy đủ ứng dụng FSM 4 chế độ + bộ đếm tăng/giảm (`0..99`) bằng `WK_UP`, `K0`, `K1` (Mục 4.5.2) tổ chức theo đa mô-đun `.h/.c`. | FSM, bộ đếm, mô-đun |
| **Q4.14** | *(Mở rộng có phần cứng ngoài)* Lập bảng gán chân theo Mục 4.5.3 và ghép hiển thị `g_counter` lên **LED 7 đoạn** hoặc **LCD 16×2 chế độ 4-bit** *(bài tự chọn chuyển tiếp sang học phần Ghép nối ngoại vi, không bắt buộc trong đánh giá Chương 4).* | Hiển thị GPIO mở rộng |

*Bảng 4.17 – Chín bài thực hành mở rộng kỹ năng đo kiểm, phân tích lỗi và xây dựng ứng dụng GPIO (`Q4.6–Q4.14`).*

#### Phần C – Bài tập lập trình phân tầng 3 mức trên Kit F4VE

1. **Mức 1 – Triển khai chuẩn bằng HAL (Cơ bản):**
   - Hoàn thiện ứng dụng FSM 4 chế độ và bộ đếm tăng/giảm (`Q4.12`, `Q4.13`) dùng 3 nút nhấn (`WK_UP`, `K0`, `K1`) và 2 LED (`D1`, `D3`) trên Kit F4VE, tuân thủ quy trình khởi tạo an toàn tránh lóe LED và chống dội hai cạnh.
2. **Mức 2 – Đối chiếu HAL và Thanh ghi trên Debugger (Kiểm chứng vấn đáp):**
   - Hoàn thành đầy đủ `Q4.1–Q4.5` (Bảng 4.16) và `Q4.10` (phân tích lỗi `6` so với `GPIO_PIN_6`), nộp ảnh chụp *System Viewer / SFRs* giải thích ánh xạ với 4 khối ①–④.
3. **Mức 3 – Tự phát triển thư viện mức CMSIS (Nâng cao – Phân loại):**
   - Không dùng `HAL_GPIO_*`, mở rộng thư viện `my_gpio.h/.c` (Mục 4.2.2) bổ sung hàm chọn tốc độ `OSPEEDR`, hàm ghi cụm chân theo mặt nạ 16-bit và xây dựng lại ứng dụng điều khiển `D1`/`D3` từ `WK_UP`/`K0`/`K1` kèm kiểm chứng Debugger.

### 4.6.4 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Mục 7.3.10) & Chapter 8 (General-purpose I/Os – Figure 25, Figure 26, Mục 8.4 và Table 40).
2. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 3 (Pinouts and pin description) & Section 5 (Electrical characteristics — Absolute Maximum Ratings, I/O static & AC characteristics).
3. ARM Limited, *Cortex-M4 Technical Reference Manual*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[[Lab 00 - Cai dat moi truong va Lam quen Kit F4VE|Lab 00: Cài đặt môi trường & Làm quen Kit F4VE]]** để thiết lập công cụ biên dịch, mạch nạp ST-Link và kiểm tra phần cứng Kit F4VE.
> - Xem **[[Lab 04A - Dieu khien nhap nhay LED PA6 Bare-metal va HAL|Lab 04A: Điều khiển nhấp nháy LED PA6 Bare-metal và HAL]]** để so sánh trực tiếp thao tác thanh ghi `BSRR`/`ODR` với thư viện HAL.
> - Xem **[[Lab 04B - Doc nut nhan PA0 va dieu khien LED PA6|Lab 04B: Đọc nút nhấn PA0 và điều khiển LED PA6]]** để khảo sát hiện tượng dội phím trên Oscilloscope và cài đặt chống dội phím phi khóa.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 03 - Cơ sở ngôn ngữ C trong lập trình Bare-Metal|← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 05 - Bộ định thời System Tick Timer SysTick|Chương 5: Bộ định thời System Tick Timer (SysTick) →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_04 #gpio #cmsis #hal_driver #cubemx #debugger
