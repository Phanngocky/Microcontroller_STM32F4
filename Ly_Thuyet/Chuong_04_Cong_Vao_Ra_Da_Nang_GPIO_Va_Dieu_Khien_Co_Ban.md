> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 5: Bộ định thời System Tick Timer (SysTick) →](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)

---

# Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Chương này trình bày ngoại vi **Cổng vào ra đa năng (GPIO)** trên STM32F407 theo lộ trình **tổng quát → phân rã 4 khối → từ riêng đến chung**: kiến trúc phần cứng chân I/O (RM0090 Rev 21) và sơ đồ 4 khối (`① Chọn chế độ`, `② Ngõ ra`, `③ Ngõ vào`, `④ Kéo nội`); ví dụ cấu hình đơn giản nhất trên `PA6` bằng 3 thao tác thanh ghi; trạng thái GPIO sau Reset và 10 thanh ghi CMSIS; lập trình Bare-metal cùng thư viện tự tạo `my_gpio.h/.c`; cấu hình STM32CubeMX, lập trình HAL GPIO, quy trình khởi tạo an toàn và 5 bài khảo sát Debugger (`Q4.1–Q4.5`) trên Kit STM32F407VET6 (F4VE).

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Phân tích sơ đồ tổng quát một chân GPIO (RM0090 Rev 21, Figure 25) và phân rã thành 4 khối chức năng cốt lõi (`① Chọn chế độ`, `② Ngõ ra`, `③ Ngõ vào`, `④ Kéo nội`).
> 2. Phân biệt tầng đệm Push-Pull với Open-Drain, giải thích giới hạn dòng chân GPIO theo Datasheet STM32F407xx, trạng thái thả nổi (Floating) và hiện tượng dội phím cơ học.
> 3. Trình bày trạng thái sau Reset của các cổng GPIO và chức năng 10 thanh ghi CMSIS [RM0090 Rev 21, Mục 8.4.11 – Table 40], điều kiện cấp xung `RCC->AHB1ENR` và cơ chế ghi đơn lẻ của `BSRR`.
> 4. Viết chương trình điều khiển LED (`PA6`, `PA7`) và đọc nút nhấn (`PA0`, `PE3`, `PE4`) bằng thanh ghi trực tiếp; đóng gói được thư viện tự tạo `my_gpio.h/.c` không phụ thuộc HAL.
> 5. Sử dụng STM32CubeMX để cấu hình chân GPIO và vận dụng cấu trúc `GPIO_InitTypeDef`, các hàm HAL GPIO cùng thuật toán chống dội phím phi khóa trên Kit F4VE.
> 6. Kiểm chứng trực tiếp giá trị thanh ghi (`RCC->AHB1ENR`, `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `ODR`, `IDR`) và mã hợp ngữ Disassembly trên Debugger (Keil MDK / STM32CubeIDE).

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc lõi ARM Cortex-M4, bus AHB1 và bản đồ bộ nhớ ngoại vi STM32F407.
> - Chương 2: Quản lý xung nhịp hệ thống RCC và cơ chế Clock Gating trên bus AHB1.
> - Chương 3 (Mục 3.5 – 3.10): Con trỏ cấu trúc chuẩn CMSIS-Device, từ khóa `volatile` và thao tác trường bit (`|=`, `&= ~`).

---

## 4.1 Kiến trúc phần cứng và hệ thống thanh ghi GPIO

### 4.1.1 Kiến trúc phần cứng của chân GPIO trên STM32F407

Khác với các cổng I/O đơn giản cố định hướng trên nhiều vi điều khiển 8-bit cổ điển, mỗi chân GPIO của STM32F407 là một nút giao tiếp đa cấu hình có thể lập trình độc lập bằng phần mềm:

- **Đa hướng linh hoạt (Vào, Ra hoặc Hai chiều):** Từng chân trong cùng một cổng 16-bit có thể cấu hình riêng rẽ thành **ngõ vào (Input)**, **ngõ ra (Output)**, hoặc vận hành **vừa ra vừa vào**. Ngay cả khi cấu hình ngõ ra (đặc biệt ở chế độ cực máng hở), đường đệm ngõ vào vẫn nối song song tới chân vật lý nên CPU luôn đọc lại được mức điện áp thực tế trên đường dây.
- **Đa cấu trúc điện học tích hợp sẵn:** Tầng ngõ ra cho phép chuyển đổi giữa **đẩy-kéo (Push-Pull)** và **cực máng hở (Open-Drain)**, đồng thời chọn **4 mức độ dốc sườn (`OSPEEDR`)**. Phía ngõ vào tích hợp **mạch Schmitt Trigger** chống nhiễu và **điện trở kéo lên/kéo xuống nội (`PUPDR`)** giúp giảm đáng kể linh kiện rời bên ngoài.
- **Đa chức năng ghép nối và bảo vệ:** Ngoài chế độ GPIO số thuần túy, mỗi chân có thể chuyển sang **chức năng thay thế (`AF0–AF15`)** cho ngoại vi nội (Timer, UART, SPI, I2C) hoặc **chế độ tương tự (`Analog`)** nối ADC/DAC. Đa số chân hỗ trợ **chịu điện áp `5 V` (`FT`)** và cơ chế **khóa cấu hình (`LCKR`)** chống ghi nhầm khi hệ thống đang chạy.

Để đáp ứng đồng thời các đặc thù trên trong cùng một chân vật lý, nhà sản xuất thiết kế mạch phần cứng bên trong mỗi chân I/O như sơ đồ tổng quát ở **Hình 4.1**:

<div align="center">

![Sơ đồ cấu trúc tổng quát một chân I/O chịu điện áp 5 V trên STM32F407](assets/ch04/fig_04_1_gpio_5v_tolerant.png)

*Hình 4.1 – Cấu trúc phần cứng tổng quát một chân I/O chịu điện áp `5 V` trên STM32F407 (Phỏng theo RM0090 Rev 21, Figure 25 – "Basic structure of a five-volt tolerant I/O port bit").*

</div>

### 4.1.2 Sơ đồ khối và chức năng các khối

Sơ đồ phần cứng gốc ở Hình 4.1 thể hiện đầy đủ mọi đường mạch từ mức transistor (cặp P-MOS/N-MOS, diode bảo vệ ESD, nhánh Analog, bộ ghép kênh AF, Schmitt Trigger và điện trở kéo nội). Tuy nhiên, khi mới tiếp cận GPIO cơ bản, việc đọc trực tiếp toàn bộ sơ đồ này dễ gây quá tải vì chứa nhiều nhánh thuộc các chương sau.

Vì vậy, ta lược bớt các nhánh chuyên sâu trên Hình 4.1 và gom phần điều khiển GPIO cốt lõi thành **4 khối chức năng ①–④** trên **Hình 4.2**. Bốn khối này ánh xạ trực tiếp với các thanh ghi và hàm HAL trong chương này:

<div align="center">

![Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO](assets/ch04/fig_04_1b_gpio_4blocks.png)

*Hình 4.2 – Sơ đồ phân rã 4 khối chức năng cốt lõi của một chân GPIO: Khối ① Chọn chế độ, Khối ② Tầng lái ngõ ra, Khối ③ Tầng đệm ngõ vào và Khối ④ Điện trở kéo nội (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Bốn khối chức năng trên Hình 4.2 không hoạt động tách rời mà phối hợp quanh cùng một nút chân I/O vật lý:

- **Khối ① – Chọn chế độ (*I/O configuration*):** Dùng `MODER` (và `AFRL`/`AFRH`) điều phối toàn bộ đường tín hiệu tới chân vật lý. Khối này quyết định kích hoạt **Khối ②** (Output), ngắt Khối ② để nhận tín hiệu qua **Khối ③** (Input), chuyển quyền cho ngoại vi (AF) hoặc ngắt mạch số và **Khối ④** cho chế độ Analog.
- **Khối ② – Tầng lái ngõ ra (*Output driver*):** Nhận dữ liệu từ `ODR`/`BSRR` để điều khiển cặp P-MOS/N-MOS theo chế độ Push-Pull hoặc Open-Drain (`OTYPER`) cùng độ dốc sườn (`OSPEEDR`). Khối này đấu song song với **Khối ③** tại chân vật lý; khi chuyển sang chế độ Input, Khối ② ngắt (trở kháng cao) để không cản trở tín hiệu vào.
- **Khối ③ – Tầng đệm ngõ vào (*Input driver – Schmitt trigger*):** Chuyển điện áp tại chân thành mức logic `0`/`1` qua mạch Schmitt Trigger chống nhiễu ngưỡng rồi chốt vào `IDR`. Nhờ đấu song song với **Khối ②**, ngay cả khi chân ở chế độ Output (đặc biệt Open-Drain), Khối ③ vẫn đọc ngược được mức điện áp thực tế tại chân.
- **Khối ④ – Điện trở kéo nội (*Pull-up / Pull-down*):** Đóng/ngắt điện trở kéo lên $V_{DD}$ hoặc kéo xuống $V_{SS}$ qua `PUPDR` để cố định mức áp nền trên chân. Khối này phối hợp trực tiếp với **Khối ③** nhằm chống thả nổi (*Floating*) khi làm Input, và có thể hỗ trợ kéo lên nhẹ cho chế độ Open-Drain của **Khối ②** (tự ngắt khi chọn Analog).

*(Các nhánh ngoài phạm vi Chương 4 trên Hình 4.1: **diode bảo vệ ESD** xem Datasheet STM32F407xx. **Bộ ghép kênh AF** cho Timer/UART xem Chương 7–11; **đường Analog** nối ADC/DAC xem Chương 10.)*

| Khối | Tên trong RM0090 Rev 21 | Thanh ghi / bit liên quan | Trường / Hàm HAL tương ứng |
| :-: | :--- | :--- | :--- |
| **① Chọn chế độ** | *I/O configuration, alternate function selection* | `MODER`, `AFRL`, `AFRH` | `GPIO_InitTypeDef.Mode`, `.Alternate` |
| **② Ngõ ra** | *Output driver, output control* | `ODR`, `BSRR`, `OTYPER`, `OSPEEDR` | `HAL_GPIO_WritePin()`, `.Mode` (`PP`/`OD`), `.Speed` |
| **③ Ngõ vào** | *Input driver (Schmitt trigger)* | `IDR` | `HAL_GPIO_ReadPin()` |
| **④ Kéo nội** | *Pull-up / pull-down* | `PUPDR` | `GPIO_InitTypeDef.Pull` |

*Bảng 4.1 – Bảng đối chiếu 4 khối chức năng GPIO giữa sơ đồ RM0090, thanh ghi CMSIS và thư viện HAL.*

### 4.1.3 Nguyên lý hoạt động chi tiết của các khối chức năng

Từ sơ đồ 4 khối ở Hình 4.2, ta phân tích cụ thể cơ chế điện học của từng nhóm khối trước khi áp dụng vào ví dụ cấu hình đầu tiên.

#### 1. Khối ② – Tầng lái ngõ ra (Push-Pull, Open-Drain, tốc độ sườn và giới hạn dòng)

Tầng lái ngõ ra dùng cặp transistor P-MOS (phía trên) và N-MOS (phía dưới) để áp đặt trạng thái lên chân vật lý theo hai chế độ (Hình 4.3 và Hình 4.4):

<div align="center">

![Cấu trúc mạch ngõ ra cực máng hở Open-Drain với Transistor N-MOS](assets/ch04/fig_04_3_open_drain_circuit.png)

*Hình 4.3 – Cấu trúc mạch ngõ ra cực máng hở (Open-Drain Output) thuộc Khối ② với Transistor N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

<div align="center">

![Cấu trúc mạch ngõ ra đẩy kéo Push-Pull với cặp Transistor P-MOS và N-MOS](assets/ch04/fig_04_4_push_pull_circuit.png)

*Hình 4.4 – Cấu trúc mạch ngõ ra đẩy-kéo (Push-Pull Output) thuộc Khối ② với cặp Transistor P-MOS và N-MOS (Nguồn: Giáo trình STM32F4, minh họa theo RM0090).*

</div>

- **Chế độ Push-Pull (Đẩy-Kéo):** P-MOS và N-MOS hoạt động luân phiên. Khi xuất mức `1`, P-MOS dẫn nối chân lên $V_{DD}$ (**cấp dòng – Source**). Khi xuất mức `0`, N-MOS dẫn kéo chân xuống $V_{SS}$ (**rút dòng – Sink**). Chế độ này phù hợp để lái LED, mạch đệm Relay và đường truyền tốc độ cao.
- **Chế độ Open-Drain (Cực máng hở):** P-MOS bị ngắt hoàn toàn; chỉ N-MOS kéo chân xuống `0 V` khi xuất mức `0`. Khi xuất mức `1`, N-MOS ngắt và chân vào trạng thái trở kháng cao (**High-Z**), nên cần điện trở kéo lên bên ngoài để đạt mức cao. Chế độ này mang lại hai ứng dụng chính:
  1. **Phối hợp mức điện áp (Level Shifting):** Có thể nối trở kéo lên nguồn `5 V` ngoài, nhưng **chỉ áp dụng cho chân chịu 5 V (ký hiệu FT)**. Mạch phải đáp ứng đúng giới hạn *Absolute Maximum Ratings* trong Datasheet (nguồn $V_{DD}$ hợp lệ, không vượt $V_{DD} + 4\text{ V}$, tắt trở kéo nội) và không dùng cho chân `TTa` hoặc chân chỉ chịu `3,3 V`.
  2. **Nối dây dạng AND (Wired-AND):** Nhiều thiết bị dùng chung một đường tín hiệu như bus I2C hoặc One-Wire *(học ở học phần ghép nối)* khi mọi ngõ ra trên bus đều là Open-Drain và có trở kéo lên ngoài phù hợp.

> [!WARNING] **Giới hạn dòng chân GPIO (Datasheet STM32F407xx, Section 5):**
> Giá trị **25 mA** mỗi chân là **giới hạn chịu đựng tuyệt đối (Absolute Maximum Rating)**, không phải dòng làm việc liên tục khuyến nghị. Trong điều kiện tiêu chuẩn, mức áp `V_OL` / `V_OH` được đảm bảo ở dòng cỡ `±8 mA` (tới `±20 mA` sẽ gây sụt áp lớn hơn). Ngoài ra, **tổng dòng qua các chân nguồn $V_{DD}$ / $V_{SS}$ toàn chip bị giới hạn ở 120 mA**. Với tải lớn (rơ-le, động cơ, cụm LED), bắt buộc dùng transistor hoặc IC đệm.

- **Tốc độ sườn chuyển mạch (`OSPEEDR`):** Chọn 4 mức độ dốc sườn (`Low`, `Medium`, `High`, `Very High`) để cân bằng giữa tốc độ đáp ứng và mức nhiễu điện từ (EMI). Thanh ghi này không gắn cố định với một tần số MHz duy nhất; tần số tối đa thực tế phụ thuộc điện áp $V_{DD}$ và điện dung tải $C_L$ (*I/O AC characteristics*, Datasheet STM32F407xx).

#### 2. Khối ③ và Khối ④ – Tầng đệm ngõ vào và điện trở kéo nội

Khi cấu hình chân làm ngõ vào (`Input`), tầng lái ngõ ra (Khối ②) bị ngắt; tín hiệu đi qua **Khối ③** và được cố định mức nghỉ bởi **Khối ④**:
- **Mạch Schmitt Trigger (Khối ③):** Có đặc tính trễ ngưỡng (Hysteresis) giữa ngưỡng chuyển lên và ngưỡng chuyển xuống. Nhờ đó mạch tăng khả năng chống nhiễu khi tín hiệu chuyển mức chậm hoặc dao động nhỏ quanh vùng ngưỡng, rồi chốt vào thanh ghi `IDR`.
- **Trạng thái thả nổi (Floating):** Nếu chân Input chọn `No pull` (`PUPDR = 00`) và không nối nguồn áp xác định ngoài, ngõ vào CMOS trở kháng cao (dòng rò chỉ cỡ micro-ampe) dễ bị nhiễu điện từ trường làm giá trị `IDR` trôi bất định giữa `0` và `1`.
- **Điện trở kéo nội (Khối ④ – `PUPDR`):** Giá trị điển hình khoảng `40 kΩ` (dải tham khảo `30 kΩ – 50 kΩ` theo Datasheet STM32F407xx):
  - **Pull-up nội (`01`):** Giữ mức HIGH (`3,3 V`) khi nút nhấn hở; dùng cho nút nhấn nối GND (Active-Low như `K0`/`K1` trên Kit F4VE).
  - **Pull-down nội (`10`):** Giữ mức LOW (`0 V`) khi nút nhấn hở; dùng cho nút nhấn nối `3,3 V` (Active-High như `WK_UP` trên Kit F4VE).
- **Hiện tượng dội phím cơ học (Key Bouncing):** Khi nhấn hoặc nhả nút cơ khí, tiếp điểm kim loại nảy nhiều lần trong khoảng thời gian ngắn (mức tham khảo **`5 ms – 20 ms`** trên nút xúc giác phổ thông, có thể đo trực tiếp bằng Oscilloscope ở **Lab 04B**). Vì CPU chạy tới 168 MHz, cần dùng thuật toán chống dội phần mềm (Debouncing) hoặc mạch lọc RC để tránh đếm nhiều lần cho một cú nhấn.

#### 3. Khối ① – Chọn chế độ và trạng thái GPIO sau Reset

Ngay sau khi vi điều khiển Reset, hầu hết các chân GPIO đều ở chế độ **Input Floating (`MODER = 00`, `PUPDR = 00`)**. Riêng 5 chân mặc định dành cho giao diện nạp và gỡ lỗi **JTAG/SWD** (`PA13`, `PA14`, `PA15`, `PB3`, `PB4`) được phần cứng gán sẵn sang chế độ **Alternate Function (`AF0`)** với tốc độ và trở kéo riêng như tổng hợp trong Bảng 4.2 [RM0090 Rev 21, Mục 8.4.1–8.4.4]:

| Cổng GPIO | `MODER` sau Reset | `OSPEEDR` sau Reset | `PUPDR` sau Reset | Giải thích các bit khác `0` |
| :-: | :-: | :-: | :-: | :--- |
| **`GPIOA`** | `0xA800 0000` | `0x0C00 0000` | `0x6400 0000` | `PA15/14/13` = AF0 (`JTDI`, `SWCLK`, `SWDIO`); `PA13` Very High Speed; `PA15/13` Pull-up, `PA14` Pull-down |
| **`GPIOB`** | `0x0000 0280` | `0x0000 00C0` | `0x0000 0100` | `PB4/PB3` = AF0 (`NJTRST`, `JTDO`); `PB3` Very High Speed; `PB4` Pull-up |
| **`GPIOC`..`I`** | `0x0000 0000` | `0x0000 0000` | `0x0000 0000` | Toàn bộ 16 chân ở trạng thái Input Floating, Low Speed |

*Bảng 4.2 – Trạng thái mặc định sau Reset của các thanh ghi cấu hình GPIO trên STM32F407 (Phỏng theo RM0090 Rev 21, Mục 8.4.1–8.4.4, trang 284–285).*

*(Các thanh ghi `OTYPER`, `ODR`, `BSRR`, `LCKR`, `AFRL`, `AFRH` đều có giá trị Reset bằng `0x0000 0000`; riêng `IDR` phụ thuộc mức điện áp thực tế tại chân.)*

### 4.1.4 Ví dụ cấu hình ngõ ra Push-Pull

Sau khi nắm nguyên lý 4 khối chức năng, ta xét ngay bài toán điều khiển **LED1 (`D1 – PA6`, Active-Low)** trên Kit F4VE (Hình 4.5) trước khi đi vào toàn bộ 10 thanh ghi. Đây là ví dụ đơn giản nhất khi cấu hình một chân GPIO làm ngõ ra, vì chỉ cần kích hoạt **Khối ①** và **Khối ②**; Khối ③ và Khối ④ chưa cần sử dụng.

<div align="center">

![Đường tín hiệu khi cấu hình PA6 làm ngõ ra Push-Pull kích hoạt Khối 1 và Khối 2](assets/ch04/fig_04_pa6_minimal_path.png)

*Hình 4.5 – Đường tín hiệu thực tế khi cấu hình `PA6` làm ngõ ra Push-Pull điều khiển LED1: chỉ kích hoạt Khối ① (`MODER6 = 01`) và Khối ② (`OTYPER6 = 0`, `BSRR`), Khối ③ và ④ giữ trạng thái nghỉ (Phỏng theo RM0090 Rev 21, Figure 25).*

</div>

Sau khi bật xung nhịp `GPIOA` (`RCC->AHB1ENR |= (1UL << 0);`), toàn bộ thao tác chỉ gồm 3 lệnh thanh ghi cốt lõi:

```c
/* 1. Khối ①: Đặt MODER6 [13:12] = 01 (General purpose Output) */
GPIOA->MODER = (GPIOA->MODER & ~(0x3UL << 12)) | (0x1UL << 12);

/* 2. Khối ②: Đảm bảo OTYPER6 = 0 (Push-Pull, mặc định sau Reset đã bằng 0) */
GPIOA->OTYPER &= ~(1UL << 6);

/* 3. Khối ②: Ghi BSRR để điều khiển PA6 (LED1 Active-Low: 0 V = Sáng, 3,3 V = Tắt) */
GPIOA->BSRR = (1UL << 22);   /* BR6 = 1 -> kéo PA6 xuống 0 V -> LED1 SÁNG */
GPIOA->BSRR = (1UL << 6);    /* BS6 = 1 -> kéo PA6 lên 3,3 V -> LED1 TẮT  */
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

*Bảng 4.3 – Bản đồ 10 thanh ghi 32-bit của mỗi cổng GPIO gắn với 4 khối chức năng (Phỏng theo RM0090 Rev 21, Mục 8.4.11 – Table 40).*

> [!WARNING] **Điều kiện tiên quyết – Cấp xung nhịp ngoại vi (`RCC->AHB1ENR`):**
> Theo [RM0090 Rev 21, Chương 7, Mục 7.3.10, trang 244], xung nhịp đến mọi cổng GPIO trên bus AHB1 mặc định bị ngắt sau Reset (Clock Gating). Trước khi truy cập bất kỳ cổng nào, ta bắt buộc bật bit tương ứng trong `RCC->AHB1ENR` (`0x4002 3830`): `GPIOAEN` (Bit 0) đến `GPIOEEN` (Bit 4), `GPIOHEN` (Bit 7), kèm lệnh đọc giả `(void)RCC->AHB1ENR;` để đồng bộ bus. Nếu chưa bật clock, thao tác đọc/ghi thanh ghi GPIO sẽ không có hiệu lực.

> [!NOTE] **Đối chiếu phần cứng với Kit STM32F407VET6 (Gói vỏ LQFP100):**
> - **Gói vỏ LQFP100 (82 chân I/O khả dụng):** Năm cổng `GPIOA–GPIOE` đưa ra đủ 16 chân/cổng (`80` chân); `GPIOH` chỉ đưa ra 2 chân (`PH0`, `PH1` nối thạch anh 8 MHz); các cổng `GPIOF`, `GPIOG`, `GPIOI` không có chân vật lý trên package LQFP100.
> - **Linh kiện gắn sẵn trên Kit F4VE:** `PA13`/`PA14` nối mạch nạp **SWD** (`SWDIO`/`SWCLK`); **LED1 (`D1 – PA6`)** và **LED2 (`D3 – PA7`)** là **Active-Low**; nút **`WK_UP` (`PA0`)** là **Active-High**; nút **`K0` (`PE4`)** và **`K1` (`PE3`)** là **Active-Low**.

#### Chi tiết bản đồ bit các thanh ghi chính

1. **`GPIOx->MODER` (Khối ①, `+0x00`):** `00` = Input, `01` = Output, `10` = Alternate Function, `11` = Analog (Hình 4.6).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_MODER theo RM0090 Rev 21](assets/ch04/fig_04_6_gpio_moder.png)

*Hình 4.6 – Bản đồ thanh ghi `GPIOx_MODER` (thuộc Khối ①; Phỏng theo RM0090 Rev 21, Mục 8.4.1).*

</div>

2. **`GPIOx->OTYPER` (Khối ②, `+0x04`):** `0` = Push-Pull (mặc định), `1` = Open-Drain (Hình 4.7).

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OTYPER theo RM0090 Rev 21](assets/ch04/fig_04_7_gpio_otyper.png)

*Hình 4.7 – Bản đồ thanh ghi `GPIOx_OTYPER` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.2).*

</div>

3. **`GPIOx->OSPEEDR` (Khối ②, `+0x08`):** Chọn 4 mức đặc tính sườn chuyển mạch theo Hình 4.8 và Bảng 4.4.

<div align="center">

![Bản đồ bit thanh ghi GPIOx_OSPEEDR theo RM0090 Rev 21](assets/ch04/fig_04_8_gpio_ospeedr.png)

*Hình 4.8 – Bản đồ thanh ghi `GPIOx_OSPEEDR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.3).*

</div>

| Mã 2-bit | Mức tốc độ (RM0090 / HAL) | Đặc tính sườn chuyển mạch | Ứng dụng khuyến nghị |
| :-: | :--- | :--- | :--- |
| `00` | `Low speed` (`GPIO_SPEED_FREQ_LOW`) | Sườn êm nhất, nhiễu EMI và dòng đỉnh thấp nhất | LED đơn, nút nhấn, tín hiệu điều khiển chậm |
| `01` | `Medium speed` (`GPIO_SPEED_FREQ_MEDIUM`) | Sườn chuyển mạch trung bình | I2C, USART, bus song song tốc độ vừa |
| `10` | `High speed` (`GPIO_SPEED_FREQ_HIGH`) | Sườn chuyển mạch nhanh | SPI, PWM tần số cao |
| `11` | `Very high speed` (`GPIO_SPEED_FREQ_VERY_HIGH`) | Sườn dốc nhất (cần bố trí mạch chống nhiễu tốt) | SDIO, Ethernet MII/RMII, USB OTG, FSMC |

*Bảng 4.4 – Bốn mức đặc tính sườn chuyển mạch trong thanh ghi `GPIOx_OSPEEDR`.*

4. **`GPIOx->PUPDR` (Khối ④, `+0x0C`):** `00` = No pull, `01` = Pull-up, `10` = Pull-down, `11` = Reserved (Hình 4.9).

<div align="center">

![Bản đồ bit và bảng cấu hình thanh ghi GPIOx_PUPDR trên STM32F407](assets/ch04/fig_04_9_gpio_pupdr.png)

*Hình 4.9 – Bản đồ thanh ghi và bảng cấu hình `GPIOx_PUPDR` (thuộc Khối ④; Phỏng theo RM0090 Rev 21, Mục 8.4.4).*

</div>

5. **`GPIOx->IDR` (Khối ③, `+0x10`):** Thanh ghi chỉ đọc phản ánh mức logic thực tế trên 16 chân (Hình 4.10).

<div align="center">

![Bản đồ bit thanh ghi ngõ vào GPIOx_IDR theo RM0090 Rev 21](assets/ch04/fig_04_10_gpio_idr.png)

*Hình 4.10 – Bản đồ thanh ghi `GPIOx_IDR` (thuộc Khối ③; Phỏng theo RM0090 Rev 21, Mục 8.4.5).*

</div>

6. **`GPIOx->ODR` (`+0x14`) và `GPIOx->BSRR` (`+0x18`, đều thuộc Khối ② – Hình 4.11 và Hình 4.12):**
   - Sửa bit trên `ODR` bằng `|=` hoặc `&= ~` thực hiện chu trình 3 bước **Read-Modify-Write (`LDR → ORR/BIC → STR`)**. Nếu có ngắt xen ngang giữa bước đọc và bước ghi để sửa một chân khác trên cùng cổng, lệnh `STR` sau đó sẽ ghi đè làm mất cập nhật của ngắt (lỗi tranh chấp **Race Condition**).
   - Thanh ghi chỉ ghi **`BSRR`** tách thành 16 bit thấp `BS[15:0]` (ghi `1` để SET lên `3,3 V`) và 16 bit cao `BR[15:0]` (ghi `1` để RESET về `0 V`; nếu ghi `1` cả hai, `BS` được ưu tiên theo RM0090). Ghi vào `BSRR` là **một thao tác ghi thanh ghi đơn lẻ (`STR`)**, không đọc `ODR` và không làm ảnh hưởng các chân khác trên cùng cổng. Lưu ý `BSRR` chỉ hỗ trợ Set/Reset, không có chức năng Toggle trực tiếp.

<div align="center">

![Bản đồ bit thanh ghi dữ liệu ngõ ra GPIOx_ODR theo RM0090 Rev 21](assets/ch04/fig_04_11_gpio_odr.png)

*Hình 4.11 – Bản đồ thanh ghi `GPIOx_ODR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.6).*

</div>

<div align="center">

![Bản đồ bit thanh ghi đặt xóa đơn lẻ GPIOx_BSRR theo RM0090 Rev 21](assets/ch04/fig_04_12_gpio_bsrr.png)

*Hình 4.12 – Bản đồ thanh ghi `GPIOx_BSRR` (thuộc Khối ②; Phỏng theo RM0090 Rev 21, Mục 8.4.7).*

</div>

7. **`GPIOx->LCKR` (`+0x1C`):** Khóa các thanh ghi **cấu hình** (`MODER`, `OTYPER`, `OSPEEDR`, `PUPDR`, `AFRL`, `AFRH`) tới lần Reset kế tiếp qua chuỗi khóa bit `LCKK`; không khóa dữ liệu `IDR`/`ODR`/`BSRR`.
8. **`GPIOx->AFR[0]` (`AFRL`, `+0x20`) & `GPIOx->AFR[1]` (`AFRH`, `+0x24`, thuộc Khối ①):** Chọn 1 trong 16 chức năng thay thế `AF0–AF15` cho STM32F405xx/07xx theo Bảng 4.5 (ví dụ `PA9` làm `USART1_TX` ghi `0x7` vào `AFR[1]` bit `[7:4]`):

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

*Bảng 4.5 – Bảng đầy đủ 16 chức năng thay thế `AF0–AF15` trên STM32F405xx/07xx (Phỏng theo RM0090 Rev 21, Figure 26, trang 275).*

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

### 4.2.2 Đóng gói thư viện GPIO mức CMSIS

Khi cần xây dựng thư viện mức thấp không phụ thuộc HAL (dùng trong các bài tập phân loại Mức 3), ta đóng gói các thao tác thanh ghi cho cả 4 khối thành cặp tệp `.h/.c`:

```c
/* ==================== FILE: my_gpio.h ==================== */
#ifndef MY_GPIO_H
#define MY_GPIO_H

#include "stm32f4xx.h"

typedef enum { MY_GPIO_IN = 0, MY_GPIO_OUT = 1, MY_GPIO_AF = 2, MY_GPIO_ANALOG = 3 } MyGpioMode_t;
typedef enum { MY_GPIO_NOPULL = 0, MY_GPIO_PULLUP = 1, MY_GPIO_PULLDOWN = 2 }       MyGpioPull_t;

void    MyGPIO_EnableClock(GPIO_TypeDef *port);
void    MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                         uint8_t open_drain, MyGpioPull_t pull);
void    MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level);
void    MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin);
uint8_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin);

#endif /* MY_GPIO_H */
```

```c
/* ==================== FILE: my_gpio.c ==================== */
#include "my_gpio.h"

void MyGPIO_EnableClock(GPIO_TypeDef *port) {
    if (port == GPIOA)      { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN; }
    else if (port == GPIOB) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOBEN; }
    else if (port == GPIOC) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOCEN; }
    else if (port == GPIOD) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIODEN; }
    else if (port == GPIOE) { RCC->AHB1ENR |= RCC_AHB1ENR_GPIOEEN; }
    (void)RCC->AHB1ENR;
}

void MyGPIO_ConfigPin(GPIO_TypeDef *port, uint8_t pin, MyGpioMode_t mode,
                      uint8_t open_drain, MyGpioPull_t pull) {
    uint32_t shift2 = (uint32_t)pin * 2U;
    port->MODER   = (port->MODER   & ~(0x3UL << shift2)) | ((uint32_t)mode << shift2);
    port->OTYPER  = (port->OTYPER  & ~(1UL << pin))      | ((uint32_t)(open_drain ? 1U : 0U) << pin);
    port->OSPEEDR &= ~(0x3UL << shift2);                 /* Low speed mặc định */
    port->PUPDR   = (port->PUPDR   & ~(0x3UL << shift2)) | ((uint32_t)pull << shift2);
}

void MyGPIO_WritePin(GPIO_TypeDef *port, uint8_t pin, uint8_t level) {
    port->BSRR = level ? (1UL << pin) : (1UL << (pin + 16U));
}

void MyGPIO_TogglePin(GPIO_TypeDef *port, uint8_t pin) {
    uint32_t mask = (1UL << pin);
    uint32_t odr  = port->ODR;
    port->BSRR    = ((odr & mask) << 16U) | (~odr & mask);
}

uint8_t MyGPIO_ReadPin(GPIO_TypeDef *port, uint8_t pin) {
    return (port->IDR & (1UL << pin)) ? 1U : 0U;
}
```

---

## 4.3 Cấu hình CubeMX và lập trình GPIO bằng STM32Cube HAL

### 4.3.1 Khởi tạo dự án và cấu hình chân GPIO trên STM32CubeMX

1. **Chọn vi điều khiển (`MCU Selector`):** Tìm và chọn mã chip **`STM32F407VETx`** của Kit F4VE (Hình 4.13).

<div align="center">

![Chọn vi điều khiển STM32F407VET6 trên STM32CubeMX](assets/ch04/cubemx_01_mcu_selector.png)

*Hình 4.13 – Lựa chọn vi điều khiển STM32F407VET6 trên STM32CubeMX (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

2. **Bật mạch nạp SWD (`System Core → SYS → Debug = Serial Wire`):** Bảo vệ `PA13`/`PA14` khỏi bị cấu hình nhầm thành GPIO thường (Hình 4.14).

<div align="center">

![Cấu hình giao diện nạp gỡ lỗi Serial Wire trên STM32CubeMX](assets/ch04/cubemx_02_sys_swd.png)

*Hình 4.14 – Cấu hình mạch nạp gỡ lỗi Serial Wire (SWD) trong mục System Core/SYS (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

3. **Bật thạch anh ngoài 8 MHz (`System Core → RCC → HSE = Crystal/Ceramic Resonator`):** Kích hoạt hai chân `PH0`/`PH1` cho thạch anh 8 MHz trên Kit F4VE (Hình 4.15).

<div align="center">

![Kích hoạt thạch anh ngoài HSE trong mục RCC của STM32CubeMX](assets/ch04/cubemx_03_rcc_hse.png)

*Hình 4.15 – Kích hoạt thạch anh ngoài HSE trong mục RCC (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

4. **Gán và tinh chỉnh chân `PA6` (`GPIO_Output`):** Chọn **GPIO Output Level = High** (tắt sẵn LED1 Active-Low lúc khởi động), **Mode = Output Push Pull**, **Pull = No pull-up/down**, **Speed = Low** (Hình 4.16 và Hình 4.17).

<div align="center">

![Cấu hình chân PA6 làm GPIO_Output trên STM32CubeMX](assets/ch04/cubemx_04_pa6_pinout.png)

*Hình 4.16 – Thiết lập chân `PA6` làm `GPIO_Output` trên sơ đồ chân Pinout (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Tinh chỉnh thông số ngõ ra GPIO cho chân PA6 trên STM32CubeMX](assets/ch04/cubemx_05_pa6_config.png)

*Hình 4.17 – Tinh chỉnh thông số ngõ ra cho chân `PA6` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

5. **Cấu hình Clock Tree đạt `168 MHz` và sinh mã (`Project Manager`):** Nhập `Input Frequency = 8`, chọn nguồn PLL là `HSE`, `System Clock Mux = PLLCLK`, nhập `HCLK = 168` rồi nhấn *Enter* (Hình 4.18). Chọn IDE (`MDK-ARM` hoặc `STM32CubeIDE`), tích tách file `.c/.h` theo từng ngoại vi rồi nhấn **GENERATE CODE** (Hình 4.19 và Hình 4.20).

<div align="center">

![Cấu hình cây xung nhịp HCLK 168 MHz trên STM32CubeMX](assets/ch04/cubemx_06_clock_168mhz.png)

*Hình 4.18 – Cấu hình cây xung nhịp đạt tần số `HCLK = 168 MHz` (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Thiết lập dự án và Toolchain trong Project Manager của STM32CubeMX](assets/ch04/cubemx_07_project_manager.png)

*Hình 4.19 – Thiết lập dự án và chọn Toolchain/IDE trong Project Manager (Nguồn: Chụp giao diện STM32CubeMX).*

</div>

<div align="center">

![Cây thư mục dự án STM32F407 sinh tự động trên Keil MDK-ARM](assets/ch04/keil_08_project_tree.png)

*Hình 4.20 – Cấu trúc cây thư mục dự án sinh tự động trên Keil MDK-ARM (Nguồn: Chụp giao diện Keil MDK).*

</div>

### 4.3.2 Ánh xạ `GPIO_InitTypeDef`, các hàm HAL lõi và chống dội phím

Luồng ánh xạ từ lớp thư viện HAL xuống đúng các thanh ghi của 4 khối GPIO được tổng hợp trên Hình 4.21:

<div align="center">

![Ánh xạ cấu trúc GPIO_InitTypeDef và các hàm HAL GPIO xuống thanh ghi phần cứng](assets/ch04/fig_04_19_hal_gpio_register_map.png)

*Hình 4.21 – Mối liên hệ trực tiếp giữa cấu trúc `GPIO_InitTypeDef`, các hàm vận hành STM32Cube HAL và tập thanh ghi phần cứng GPIO/RCC (Phỏng theo RM0090 Rev 21 và mã nguồn STM32CubeF4 HAL).*

</div>

Bản chất phần cứng bên dưới ba hàm vận hành lõi của HAL khớp hoàn toàn với `my_gpio.c` ở Mục 4.2.2:
- **`HAL_GPIO_WritePin(GPIOx, GPIO_Pin, PinState)`:** Ghi đơn lẻ vào `GPIOx->BSRR` (`GPIO_Pin` khi `SET`, `(uint32_t)GPIO_Pin << 16U` khi `RESET`).
- **`HAL_GPIO_TogglePin(GPIOx, GPIO_Pin)`:** Trên STM32CubeF4 hiện hành, hàm đọc `odr = GPIOx->ODR` rồi ghi `GPIOx->BSRR = ((odr & pin) << 16U) | (~odr & pin)`. Do vẫn có bước đọc `ODR` trước khi ghi `BSRR`, thao tác này không bảo đảm nguyên tử nếu nhiều ngữ cảnh cùng đảo **một** chân.
- **`HAL_GPIO_ReadPin(GPIOx, GPIO_Pin)`:** Kiểm tra `(GPIOx->IDR & GPIO_Pin) != 0` để trả về `GPIO_PIN_SET` hoặc `GPIO_PIN_RESET` (chỉ đọc **một** chân mỗi lần gọi).

**Hai cơ chế đặc trưng dùng xuyên suốt thư viện STM32Cube HAL (từ Chương 4 đến Chương 15):**

1. **Nhóm Macro thao tác mặt nạ bit (Bitmask Macros trong `stm32f4xx.h`):** Bên dưới mọi hàm HAL là bộ macro chuẩn hóa truy cập thanh ghi: `SET_BIT(REG, BIT)` (đặt bit), `CLEAR_BIT(REG, BIT)` (xóa bit), `READ_BIT(REG, BIT)` (đọc bit) và **`MODIFY_REG(REG, CLEARMASK, SETMASK)`**. Macro `MODIFY_REG` xóa các bit cũ theo `CLEARMASK` rồi nạp giá trị mới `SETMASK` trong một biểu thức, kết hợp hằng mặt nạ CMSIS (`_Pos`, `_Msk` và `GPIO_PIN_x = 1U << x`).
2. **Cơ chế trả về trạng thái `HAL_StatusTypeDef` (`HAL_OK`) và kiểm tra tham số `assert_param()`:**
   - **Cấu trúc chuẩn (`stm32f4xx_hal_def.h`):** Khác với mã Bare-metal thường bỏ qua trạng thái lỗi, phần lớn các hàm khởi tạo, khóa và truyền/nhận trong HAL (như `HAL_Init()`, `HAL_RCC_ClockConfig()`, `HAL_GPIO_LockPin()`, `HAL_TIM_Base_Init()`, `HAL_UART_Transmit()`) đều trả về kiểu liệt kê **`HAL_StatusTypeDef`** gồm 4 mã:
     - `HAL_OK` (`0x00U`): thực thi thành công và phần cứng đã xác nhận.
     - `HAL_ERROR` (`0x01U`): lỗi tham số, sai trình tự cấu hình hoặc lỗi phần cứng.
     - `HAL_BUSY` (`0x02U`): ngoại vi đang bị khóa (`__HAL_LOCK`) bởi một phiên làm việc khác chưa kết thúc.
     - `HAL_TIMEOUT` (`0x03U`): quá hạn chờ `Timeout` (đếm theo `HAL_GetTick()`) mà cờ phần cứng chưa đáp ứng, giúp chương trình thoát an toàn thay vì treo cứng.
   - **Cách vận hành bên trong hàm HAL:** Một hàm trả về `HAL_StatusTypeDef` đi qua 4 tầng kiểm soát tuần tự. Đầu tiên là kiểm tra tham số qua `assert_param()` (`IS_GPIO_PIN()`, `IS_GPIO_MODE()`; khi bật `USE_FULL_ASSERT` sẽ gọi `assert_failed(file, line)`). Tiếp theo, hàm kiểm tra khóa tài nguyên để trả `HAL_BUSY` nếu đang bận. Sau đó, hàm thực thi thanh ghi hoặc chờ cờ có giới hạn `Timeout`, rồi đọc xác nhận phần cứng trước khi trả **`HAL_OK`**.
   - **Phân tích trực tiếp trên `HAL_GPIO_LockPin()` và ví dụ thực tế tại Chương 4:** Trong nhóm GPIO, `HAL_GPIO_WritePin()` có kiểu `void`, còn `HAL_GPIO_ReadPin()` trả về `GPIO_PinState`. Riêng **`HAL_GPIO_LockPin(GPIOx, GPIO_Pin)`** trả về `HAL_StatusTypeDef` vì phải chạy đúng chuỗi ghi 4 bước lên `LCKR` (`LCKK=1|pin` → `pin` → `LCKK=1|pin` → đọc `LCKR`). Hàm đọc lại bit `LCKK` (bit 16): nếu bằng `1` thì trả **`HAL_OK`**, ngược lại trả **`HAL_ERROR`**. Ngay từ `main.c` của Chương 4 (trong `SystemClock_Config()` hay khi khóa chân điều khiển quan trọng), ta luôn kiểm tra kết quả khác `HAL_OK` để chuyển vào `Error_Handler()`:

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

**Chống dội phím phi khóa (Non-blocking Debounce):**
Các hàm tạo trễ `HAL_Delay()` và đọc mốc thời gian `HAL_GetTick()` dưới đây dựa trên bộ định thời lõi **SysTick** *(xem chi tiết ở Chương 5)*. Thay vì dùng `HAL_Delay(20)` chặn CPU, ta cài đặt máy trạng thái 3 bước không chặn:

```c
typedef enum { BUTTON_RELEASED, BUTTON_DEBOUNCE, BUTTON_PRESSED } ButtonState_t;

static ButtonState_t btn_state     = BUTTON_RELEASED;
static uint32_t      btn_last_time = 0U;

void Button_Process(void) {
    uint32_t now = HAL_GetTick();                         /* Đọc mốc ms từ SysTick (Chương 5) */
    uint8_t  raw = (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET); /* WK_UP: Active-High */

    switch (btn_state) {
        case BUTTON_RELEASED:
            if (raw) { btn_state = BUTTON_DEBOUNCE; btn_last_time = now; }
            break;
        case BUTTON_DEBOUNCE:
            if ((now - btn_last_time) >= 20U) {           /* Hết 20 ms chống dội */
                if (raw) {
                    btn_state = BUTTON_PRESSED;
                    HAL_GPIO_TogglePin(GPIOA, GPIO_PIN_6); /* Đảo LED1 (PA6) đúng 1 lần */
                } else {
                    btn_state = BUTTON_RELEASED;           /* Nhiễu giả -> hủy */
                }
            }
            break;
        case BUTTON_PRESSED:
            if (!raw) { btn_state = BUTTON_RELEASED; }
            break;
    }
}
```

### 4.3.3 Quy trình khởi tạo an toàn và đối chiếu Debugger

Trên các mạch có tải **tích cực thấp (Active-Low)** như LED1 (`D1 – PA6`) và LED2 (`D3 – PA7`) của Kit F4VE, người mới lập trình thường gặp hiện tượng **lóe sáng LED lúc cấp nguồn** (*startup glitch*): ngay khi bật nguồn hoặc Reset, LED tự chớp sáng một nhịp ngắn dù chương trình có chủ ý tắt đèn từ đầu.

- **Nguyên nhân phần cứng:** Ngay sau Reset, toàn bộ thanh ghi chốt ngõ ra `GPIOA->ODR` có giá trị mặc định bằng `0`. Nếu gọi `HAL_GPIO_Init()` chuyển `PA6` sang `Output Push-Pull` **trước**, tầng lái lập tức kéo chân xuống `0 V` làm LED sáng lên ngay. Phải đến câu lệnh tắt LED kế tiếp chân mới lên `3,3 V`, tạo ra một xung sáng giả ngắn giữa hai lệnh.
- **Tác hại thực tế:** Với LED chỉ gây nháy mất thẩm mỹ, nhưng nếu chân GPIO tích cực thấp điều khiển **rơ-le, còi báo, van điện từ, chân kích công suất** hoặc **chân Reset/Chip-Select của IC ngoại vi**, xung giả ngắn này có thể gây đóng cắt nhầm, giật cơ cấu chấp hành hoặc làm treo thiết bị lúc khởi động.
- **Hướng khắc phục:** Ghi sẵn mức nghỉ an toàn (`GPIO_PIN_SET = 3,3 V` cho tải Active-Low) vào `BSRR`/`ODR` **trước** khi gọi `HAL_GPIO_Init()` chuyển chân sang Output. Nhờ đó, ngay thời điểm chuyển sang ngõ ra, chân xuất thẳng mức `3,3 V` mà không đi qua `0 V`.

Trình tự 4 bước khởi tạo an toàn bằng thư viện HAL nhằm triệt tiêu hiện tượng này được minh họa trên Hình 4.22:

<div align="center">

![Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO tránh nháy LED giả lúc cấp nguồn](assets/ch04/fig_04_22_safe_init_4steps.png)

*Hình 4.22 – Trình tự 4 bước khởi tạo an toàn bằng HAL GPIO nhằm triệt tiêu xung nháy LED giả lúc cấp nguồn (Phỏng theo STM32CubeF4 HAL).*

</div>

Bên cạnh trình tự khởi tạo 4 bước ở Hình 4.22, để viết mã sạch và tránh lỗi cấu hình sai chân khi lập trình trên Kit F4VE, người học cần tuân thủ hai quy ước phần cứng và phần mềm then chốt. Thứ nhất, các linh kiện trên board có cực tính khác nhau: hai LED (`D1 – PA6`, `D3 – PA7`) và hai nút nhấn (`K0 – PE4`, `K1 – PE3`) hoạt động theo mức **Active-Low**, còn nút `WK_UP` (`PA0`) theo mức **Active-High**. Thứ hai, trường `.Pin` của HAL nhận **mặt nạ bit `(1U << n)`** (ví dụ `GPIO_PIN_6 = 0x0040`), tuyệt đối không truyền số thứ tự chân (`6`). Hai quy ước này được tổng hợp trực quan trên Hình 4.23:

<div align="center">

![Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit GPIO_PIN_x](assets/ch04/fig_04_23_f4ve_active_logic_pinmask.png)

*Hình 4.23 – Quy ước mức tích cực của LED, nút nhấn trên Kit F4VE và quy tắc mặt nạ bit `GPIO_PIN_x` trong HAL GPIO (Phỏng theo sơ đồ nguyên lý Kit F4VE và STM32CubeF4 HAL).*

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
    GPIO_InitTypeDef gpio = {0};              /* Bước 3a: Xóa rác struct cục bộ trên Stack */

    __HAL_RCC_GPIOA_CLK_ENABLE();             /* Bước 1: Cấp xung nhịp GPIOA */
    LED1_OFF();                               /* Bước 2: Nạp sẵn ODR6 = 1 trước khi sang Output */

    gpio.Pin   = GPIO_PIN_6;                  /* Bước 3b: Cấu hình PA6 Output Push-Pull, Low speed */
    gpio.Mode  = GPIO_MODE_OUTPUT_PP;
    gpio.Pull  = GPIO_NOPULL;
    gpio.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &gpio);

    gpio.Pin  = GPIO_PIN_0;                   /* Cấu hình PA0 (WK_UP) Input Pull-Down */
    gpio.Mode = GPIO_MODE_INPUT;
    gpio.Pull = GPIO_PULLDOWN;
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
| `.Alternate` | **①** | `AFR[0]` / `AFR[1]` | `GPIO_AF7_USART1`, `GPIO_AF2_TIM3`, … | Chỉ có hiệu lực với `AF_PP`/`AF_OD`; tra Bảng 4.5 |

*Bảng 4.6 – Năm trường cấu hình của cấu trúc `GPIO_InitTypeDef` gắn với 4 khối chức năng.*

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

*Bảng 4.7 – Bảng tra cứu gọn các hàm API HAL GPIO gắn với 4 khối chức năng.*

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

*Bảng 4.8 – Hệ thống Macro mặt nạ bit, kiểu kiểm tra trả về và Macro HAL GPIO dùng xuyên suốt giáo trình.*

### 4.4.2 Chẩn đoán 9 lỗi thường gặp khi lập trình GPIO

| STT | Hiện tượng quan sát | Nguyên nhân khả dĩ | Cách kiểm tra trên Debugger và khắc phục |
| :-: | :--- | :--- | :--- |
| 1 | Chân không đổi mức dù lệnh chạy | Chưa bật clock cho cổng GPIO | Xem `RCC->AHB1ENR`; gọi `__HAL_RCC_GPIOx_CLK_ENABLE()` trước `HAL_GPIO_Init()` |
| 2 | LED lóe sáng một nhịp lúc cấp nguồn | `ODR` sau Reset = `0` (mức sáng LED Active-Low) khi chuyển sang Output | Gọi `HAL_GPIO_WritePin(..., GPIO_PIN_SET)` **trước** `HAL_GPIO_Init()` |
| 3 | Chế độ chân hoạt động thất thường | Biến cục bộ `GPIO_InitTypeDef` chưa xóa rác | Luôn khai báo `GPIO_InitTypeDef gpio = {0};` |
| 4 | LED bật/tắt ngược ý đồ | Nhầm cực tính Active-Low của LED `D1`/`D3` | Dùng macro ngữ nghĩa `LED1_ON()` / `LED1_OFF()` |
| 5 | Nút nhấn đọc ngược hoặc nhảy loạn | Nhầm cực tính `WK_UP` với `K0`/`K1`, hoặc Input Floating | Kiểm tra `PUPDR` và `IDR`; chọn `PULLDOWN` cho `PA0`, `PULLUP` cho `PE3`/`PE4` |
| 6 | Không tác dụng đúng chân, lại ảnh hưởng chân khác | Truyền số chân (`6`) thay cho mặt nạ `GPIO_PIN_6` (`0x0040`) | Xem `MODER` thấy `MODER1`/`MODER2` đổi thay vì `MODER6`; luôn dùng `GPIO_PIN_x` |
| 7 | ST-Link mất kết nối nạp sau khi nạp code | Cấu hình nhầm chân `PA13` (`SWDIO`) hoặc `PA14` (`SWCLK`) | Chọn *SYS → Debug = Serial Wire*; giữ nút Reset khi bấm Connect/Erase |
| 8 | Chọn `GPIO_MODE_IT_FALLING` nhưng không vào ngắt | Chưa bật kênh ngắt tương ứng trong NVIC | Bổ sung `HAL_NVIC_SetPriority()` và `HAL_NVIC_EnableIRQ()` (Chương 6) |
| 9 | Nhấn 1 lần nhưng bộ đếm tăng nhiều lần | Dội tiếp điểm cơ khí (`5 ms – 20 ms`, đo bằng Oscilloscope ở Lab 04B) | Áp dụng máy trạng thái chống dội phi khóa (Mục 4.3.2) |

*Bảng 4.9 – Danh mục chẩn đoán 9 lỗi phổ biến khi lập trình GPIO.*

---

## 4.5 Ứng dụng tổng hợp điều khiển GPIO

Ví dụ dưới đây sử dụng thuần các chân GPIO có sẵn trên Kit F4VE (`PA6` LED1, `PA7` LED2, `PA0` nút `WK_UP` chống dội `20 ms` phi khóa) để chuyển đổi vòng tròn 3 chế độ đèn (nháy xen kẽ, nháy đồng thời, tắt hẳn) mà không chặn CPU:

```c
static uint8_t  g_mode     = 0U;   /* 0: Tắt, 1: Xen kẽ, 2: Đồng thời */
static uint32_t g_led_tick = 0U;
static uint8_t  g_phase    = 0U;

void App_LedMode_Step(void) {
    /* Đọc sự kiện nhấn WK_UP (đã chống dội non-blocking) để đổi g_mode = (g_mode + 1) % 3 */
    uint32_t now = HAL_GetTick();
    if (g_mode == 0U) {
        LED1_OFF(); LED2_OFF();
        return;
    }
    if ((now - g_led_tick) >= 400U) {
        g_led_tick = now;
        g_phase ^= 1U;
        if (g_mode == 1U) {        /* Chế độ 1: Xen kẽ */
            if (g_phase) { LED1_ON();  LED2_OFF(); }
            else         { LED1_OFF(); LED2_ON();  }
        } else {                   /* Chế độ 2: Đồng thời */
            if (g_phase) { LED1_ON();  LED2_ON();  }
            else         { LED1_OFF(); LED2_OFF(); }
        }
    }
}
```

> [!NOTE] **Hướng mở rộng sang học phần ghép nối ngoại vi:**
> Trong phạm vi học phần Vi điều khiển cơ bản, Chương 4 tập trung làm vững 4 khối phần cứng GPIO và điều khiển trực tiếp các linh kiện trên Kit F4VE. Từ nền tảng này, người học mở rộng sang ghép nối **ma trận phím bấm 4×4**, **quét đa LED 7 thanh** và **màn hình LCD ký tự HD44780 chế độ 4-bit** tại [Phụ lục mở rộng: Ghép nối ngoại vi cơ bản bằng GPIO](Phu_Luc_A_Ghep_Noi_Ngoai_Vi_Co_Ban_Bang_GPIO.md).

### 4.5.1 Đối chiếu ba cấp độ lập trình điều khiển LED (`PA6`)

Để tổng kết xuyên suốt triết lý đi từ phần cứng lên phần mềm, bảng dưới đây đối chiếu cùng thao tác bật/tắt LED1 (`PA6`, Active-Low) theo 3 cấp độ: truy cập địa chỉ tuyệt đối, dùng cấu trúc chuẩn **CMSIS-Device** (`stm32f407xx.h`), và dùng thư viện **STM32Cube HAL**:

| Cấp độ lập trình | Mã nguồn tiêu biểu (bật sáng LED1 `PA6` = mức `0`) | Đặc điểm & Mối liên hệ phần cứng |
|:---|:---|:---|
| **1. Bare-metal (địa chỉ thô)** | `*(volatile uint32_t *)0x40020018UL = (1UL << 22);` | Ghi trực tiếp xuống địa chỉ `GPIOA_BSRR` (`0x4002 0018`); dễ sai địa chỉ nếu viết tay nhiều thanh ghi. |
| **2. Bare-metal dùng CMSIS-Device** | `GPIOA->BSRR = GPIO_BSRR_BR6;` | Vẫn là lập trình trực tiếp trên thanh ghi (1 lệnh `STR`), nhưng tên thanh ghi và bitmask được chuẩn hóa bởi `stm32f407xx.h`. |
| **3. Thư viện STM32Cube HAL** | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);` | Gọi hàm bọc kiểm tra `assert_param()` rồi bên trong vẫn thực thi đúng `GPIOx->BSRR = (uint32_t)GPIO_Pin << 16U;`. |

*Bảng 4.10 – So sánh ba cấp độ lập trình cùng một thao tác điều khiển LED1 (`PA6`) trên Kit F4VE.*

---

## 4.6 Tổng kết chương, Câu hỏi vấn đáp và Bài tập phân tầng

### 4.6.1 Tóm tắt kiến thức cốt lõi

1. **4 khối chức năng cốt lõi (Hình 4.2):** Khối ① Chọn chế độ (`MODER`, `AFR`), Khối ② Ngõ ra (`ODR`, `BSRR`, `OTYPER`, `OSPEEDR`), Khối ③ Ngõ vào (Schmitt Trigger, `IDR`) và Khối ④ Kéo nội (`PUPDR`).
2. **Tầng lái ngõ ra & giới hạn dòng:** Push-Pull chủ động cấp/rút dòng; Open-Drain chỉ kéo `0 V`, cần trở kéo lên ngoài (ứng dụng Wired-AND cho I2C/One-Wire ở học phần ghép nối và giao tiếp `5 V` trên chân `FT` đúng điều kiện datasheet). Dòng `25 mA`/chân là giới hạn tuyệt đối; dòng tiêu chuẩn đảm bảo áp cỡ `±8 mA`, tổng dòng chip `120 mA`.
3. **Trạng thái sau Reset & 10 thanh ghi CMSIS:** 5 chân gỡ lỗi (`PA13/14/15`, `PB3/4`) mang giá trị khác `0` sau Reset; các chân còn lại mặc định Input Floating. Luôn bật `RCC->AHB1ENR` [RM0090 Rev 21, Mục 7.3.10] trước khi truy cập thanh ghi GPIO.
4. **Tính đơn lẻ của `BSRR` & khởi tạo an toàn:** Ghi `BSRR` tránh chu trình Read-Modify-Write của `ODR` giữa các chân độc lập (không hỗ trợ Toggle trực tiếp). Luôn nạp sẵn mức tắt trước khi chuyển `PA6`/`PA7` sang Output và khai báo `GPIO_InitTypeDef = {0}`.

### 4.6.2 Câu hỏi ôn tập và vấn đáp chấm bài

1. **Câu 1 (Khối ②):** Phân biệt Push-Pull và Open-Drain về cấu tạo transistor. Khi nào một chân Open-Drain trên STM32F407 mới được nối điện trở kéo lên nguồn `5 V`?
2. **Câu 2 (Khối ③ & ④):** Trạng thái thả nổi (Floating) là gì? Trên Kit F4VE, vì sao nút `WK_UP` (`PA0`) cần `Pull-down` còn nút `K0`/`K1` (`PE4`/`PE3`) cần `Pull-up`?
3. **Câu 3 (Khối ② – `BSRR` vs `ODR`):** Vì sao `GPIOA->ODR |= (1UL << 6)` có thể gây lỗi mất cập nhật khi có ngắt xen ngang, còn `GPIOA->BSRR = (1UL << 6)` thì tránh được? `BSRR` có hỗ trợ Toggle trực tiếp không?
4. **Câu 4 (Khối ① – `AFR`):** Để cấu hình chân `PB10` làm `I2C2_SCL` (mã `AF4`), ta ghi vào thanh ghi nào (`AFR[0]` hay `AFR[1]`), dải bit nào và giá trị bao nhiêu?
5. **Câu 5 (Trạng thái sau Reset):** Tại sao ngay sau Reset chưa chạy dòng lệnh nào, thanh ghi `GPIOA->MODER` đã có giá trị `0xA800 0000` và `GPIOB->MODER` có giá trị `0x0000 0280`?
6. **Câu 6 (HAL ↔ Debugger):** Nếu truyền nhầm `gpio.Pin = 6;` thay vì `GPIO_PIN_6`, giá trị `GPIOA->MODER` trên Debugger sẽ đổi ở những chân nào?
7. **Câu 7 (Tính toán thanh ghi dạng Hex):** Giả sử sau Reset (`GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OTYPER = 0x0000 0000`), ta cấu hình đồng thời **`PA6`** làm ngõ ra Push-Pull không kéo và **`PA0`** làm ngõ vào có trở kéo xuống (`Pull-down`), giữ nguyên các chân còn lại. Hãy tính chính xác giá trị hệ thập lục phân (Hex) của `GPIOA->MODER`, `GPIOA->OTYPER` và `GPIOA->PUPDR` sau cấu hình.

> [!TIP] **Gợi ý trả lời nhanh (đối chiếu khi tự học và vấn đáp):**
> 1. Push-Pull có cả P-MOS và N-MOS; Open-Drain chỉ dùng N-MOS kéo `0 V`. Chỉ kéo lên `5 V` trên chân **FT** đáp ứng đúng bảng *Absolute Maximum Ratings* của datasheet và tắt trở kéo nội.
> 2. Floating là ngõ vào hở không có mức áp xác định nên dễ bắt nhiễu. `WK_UP` nhấn nối `3,3 V` (Active-High) nên cần `Pull-down` giữ `0 V` lúc nhả; `K0`/`K1` nhấn nối GND (Active-Low) nên cần `Pull-up` giữ `3,3 V` lúc nhả.
> 3. `ODR |=` thực hiện Read-Modify-Write (3 lệnh `LDR/ORR/STR`) nên có thể ghi đè cập nhật của ISR xen giữa; `BSRR` chỉ là 1 lệnh ghi `STR` độc lập từng chân. `BSRR` không hỗ trợ Toggle trực tiếp.
> 4. Chân `10 ≥ 8` nằm ở `GPIOB->AFR[1]` (`AFRH`), dải bit `[11:8]`, nạp `0x4` (`0100b`).
> 5. Vì 5 chân `PA13/14/15` và `PB3/4` mặc định được gán chế độ `AF0` cho mạch nạp và gỡ lỗi JTAG/SWD (xem Bảng 4.2).
> 6. `6 = 0b0110` bật bit 1 và bit 2 nên `MODER1 [3:2]` (`PA1`) và `MODER2 [5:4]` (`PA2`) bị đổi, trong khi `MODER6 [13:12]` (`PA6`) giữ nguyên `00`.
> 7. `PA6` Output đặt `MODER[13:12] = 01` (`+0x1000`), `PA0` Input giữ `MODER[1:0] = 00` → **`GPIOA->MODER = 0xA800 1000`**. `PA6` Push-Pull giữ `OTYPER[6] = 0` → **`GPIOA->OTYPER = 0x0000 0000`**. `PA0` Pull-down đặt `PUPDR[1:0] = 10` (`+0x2`) → **`GPIOA->PUPDR = 0x6400 0002`**.

### 4.6.3 Bài tập khảo sát Debugger và Lập trình phân tầng

#### Phần A – Năm bài khảo sát trực tiếp trên Debugger (Keil MDK: *Watch, System Viewer* | STM32CubeIDE: *Live Expressions, SFRs*)

| Bài | Khối quan sát | Thiết lập & Thao tác thực hiện | Giá trị mong đợi (RM0090 Rev 21) & Câu hỏi giải thích |
| :-: | :-: | :--- | :--- |
| **Q4.1** | **①, ②, ④** | Đặt breakpoint ngay dòng đầu `main()` trước khi khởi tạo GPIO; mở *System Viewer / SFRs* đọc `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->OSPEEDR`, `GPIOB->MODER`, `GPIOC->MODER`. | `GPIOA->MODER = 0xA800 0000`, `PUPDR = 0x6400 0000`, `OSPEEDR = 0x0C00 0000`; `GPIOB->MODER = 0x0000 0280`; `GPIOC->MODER = 0x0000 0000`. *Giải thích:* Vì sao `PA13–PA15`, `PB3–PB4` có giá trị khác `0`? |
| **Q4.2** | **②** | Trên ví dụ Mục 4.1.4, chạy từng bước (Step Over) lệnh `GPIOA->BSRR = (1UL << 22);` rồi `GPIOA->BSRR = (1UL << 6);`; quan sát `ODR[6]`, `IDR[6]`, `BSRR` và LED D1. | `ODR[6]` đổi `1 → 0 → 1`; LED D1 sáng rồi tắt (Active-Low). Ô `BSRR` luôn đọc ra `0` vì là thanh ghi chỉ ghi. |
| **Q4.3** | **②** | Mở cửa sổ **Disassembly** so sánh mã máy sinh ra cho `GPIOA->ODR \|= (1UL << 6);` và `GPIOA->BSRR = (1UL << 6);`. | `ODR \|=` sinh 3 lệnh (`LDR`, `ORR`, `STR`); `BSRR =` chỉ sinh 1 lệnh ghi (`STR`). *Giải thích:* Điều này ảnh hưởng thế nào khi có ngắt xen ngang? |
| **Q4.4** | **③, ④** | Cấu hình `PA0` (`WK_UP`, Active-High) làm Input; đọc `GPIOA->IDR[0]` khi thả và khi nhấn, rồi đổi `PUPDR0` giữa `10` (Pull-down) và `00` (No pull). | Có Pull-down: thả = `0`, nhấn = `1`. Không kéo (`00`): khi thả, bit `IDR[0]` có thể trôi bất định (Floating). |
| **Q4.5** | **①–④** | Đặt breakpoint tại `HAL_GPIO_Init(GPIOA, &gpio)` cho `PA6` (`OUTPUT_PP`, `NOPULL`, `LOW`), dùng **Step Into** ghi lại `MODER`, `OTYPER`, `OSPEEDR`, `PUPDR` trước và sau khi hàm chạy. | `MODER[13:12]` chuyển sang `01`; `OTYPER[6] = 0`; `OSPEEDR[13:12] = 00`; `PUPDR[13:12] = 00`. Đối chiếu trực tiếp với đoạn mã Bare-metal ở Mục 4.2.1. |

*Bảng 4.11 – Năm bài thực hành khảo sát thanh ghi GPIO trên Debugger (`Q4.1–Q4.5`).*

#### Phần B – Bài tập lập trình GPIO thuần phân tầng trên Kit F4VE

1. **Mức 1 – Triển khai nhanh bằng HAL (Cơ bản):**
   - **Bài 1 (HAI nút `K0`/`K1` điều khiển `D1`/`D3`):** Cấu hình `PE4` (`K0`, Active-Low, Pull-up), `PE3` (`K1`, Active-Low, Pull-up), `PA6` (`D1`) và `PA7` (`D3`) bằng STM32CubeMX + HAL. Dùng các macro `K0_PRESSED()`, `K1_PRESSED()`, `LED1_ON()` ở Mục 4.3.3 sao cho nhấn `K0` bật cả hai LED, nhấn `K1` tắt cả hai LED, không lóe sáng lúc cấp nguồn.
   - **Bài 2 (Chuyển chế độ bằng máy trạng thái phi khóa):** Dùng `WK_UP` (`PA0`, Active-High, Pull-down) với thuật toán chống dội non-blocking (`HAL_GetTick()`) để chuyển vòng tròn 3 chế độ nháy của `D1`/`D3`: xen kẽ, đồng thời, tắt hẳn.
2. **Mức 2 – Đối chiếu HAL và Thanh ghi trên Debugger (Kiểm chứng vấn đáp):**
   Hoàn thành đầy đủ 5 bài khảo sát **`Q4.1` đến `Q4.5`** ở Bảng 4.11, nộp bảng chụp giá trị từ *System Viewer / SFRs* và giải thích rõ mối liên hệ với 4 khối ①–④.
3. **Mức 3 – Tự phát triển thư viện mức CMSIS (Nâng cao – Phân loại):**
   Không sử dụng bất kỳ hàm `HAL_GPIO_*` nào, viết chương trình Bare-metal chớp tắt xen kẽ LED1 (`PA6`) và LED2 (`PA7`) bằng thanh ghi `BSRR`, sau đó mở rộng thư viện tự tạo `my_gpio.h/.c` (Mục 4.2.2) bổ sung hàm chọn tốc độ `OSPEEDR` và hàm ghi cụm chân theo mặt nạ 16-bit, kiểm chứng trên Debugger và Kit F4VE.

### 4.6.4 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 7 (RCC for STM32F405xx/07xx – Mục 7.3.10) & Chapter 8 (General-purpose I/Os – Figure 25, Figure 26, Mục 8.4 và Table 40).
2. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 3 (Pinouts and pin description) & Section 5 (Electrical characteristics — Absolute Maximum Ratings, I/O static & AC characteristics).
3. ARM Limited, *Cortex-M4 Technical Reference Manual*.

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 00: Cài đặt môi trường & Làm quen Kit F4VE](../Thuc_Hanh/Lab_00_Cai_Dat_Moi_Truong_Va_Lam_Quen_Kit_F4VE.md)** để thiết lập công cụ biên dịch, mạch nạp ST-Link và kiểm tra phần cứng Kit F4VE.
> - Xem **[Lab 04A: Điều khiển nhấp nháy LED PA6 Bare-metal và HAL](../Thuc_Hanh/Lab_04A_Dieu_Khien_Nhap_Nhay_LED_PA6_Bare_Metal_Va_HAL.md)** để so sánh trực tiếp thao tác thanh ghi `BSRR`/`ODR` với thư viện HAL.
> - Xem **[Lab 04B: Đọc nút nhấn PA0 và điều khiển LED PA6](../Thuc_Hanh/Lab_04B_Doc_Nut_Nhan_PA0_Va_Dieu_Khien_LED_PA6.md)** để khảo sát hiện tượng dội phím trên Oscilloscope và cài đặt chống dội phím phi khóa.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal](Chuong_03_Co_So_Ngon_Ngu_C_Trong_Lap_Trinh_Bare_Metal.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 5: Bộ định thời System Tick Timer (SysTick) →](Chuong_05_Bo_Dinh_Thoi_System_Tick_Timer_SysTick.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_04 #gpio #cmsis #hal_driver #cubemx #debugger
