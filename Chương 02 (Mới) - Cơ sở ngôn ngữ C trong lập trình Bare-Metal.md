> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407](Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 03: Cổng vào ra đa năng GPIO và Điều khiển cơ bản →](Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md)

---

# Chương 2: Cơ sở ngôn ngữ C trong lập trình Bare-Metal (Thanh ghi)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này xây dựng cầu nối trực tiếp từ **lập trình C cơ bản** sang **thao tác thanh ghi phần cứng** trên STM32F407 trong thời lượng **2 buổi (`Buổi 02` & `Buổi 03`)**. Tuyến kiến thức đi theo trình tự tích lũy: phân biệt Bare-metal, CMSIS-Core, CMSIS-Device và HAL; cú pháp C cốt lõi (`enum`, phép dịch bit, truyền tham số hàm); kiểu dữ liệu `<stdint.h>`/`<stdbool.h>` và bố trí Little-Endian; phân biệt `Scope`, `Linkage`, `Storage duration` và phân vùng bộ nhớ; con trỏ và địa chỉ; giới hạn thực chất của `volatile` và `const`; ép kiểu địa chỉ tuyệt đối, ánh xạ `struct` kèm `_Static_assert`/`offsetof`, tính `Base Address + Offset`, thao tác bit/trường bit, tổ chức mô-đun `.h`/`.c` và bài tập phân tầng (`C3-01` đến `C3-24`) gắn với **Lab2a** (`Buổi 02`) và **Lab2b** (`Buổi 03`).

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. **Giải thích được mối liên hệ giữa một biểu thức C, địa chỉ bộ nhớ mà biểu thức truy cập và tác động của thao tác đó lên phần cứng** *(mục tiêu xuyên suốt của chương)*.
> 2. Phân biệt rõ **Bare-metal**, lập trình mức thanh ghi (*Register-level*), **CMSIS-Core**, **CMSIS-Device** và **HAL**; hiểu sự khác biệt về cơ chế địa chỉ hóa so với mô hình 8051 cổ điển.
> 3. Vận dụng cú pháp C phục vụ lập trình nhúng (`#define`, `const`, `enum`, `static`, phép dịch bit không dấu, hàm truyền tham trị/con trỏ), `<stdint.h>`, `<stdbool.h>` và quy tắc Little-Endian.
> 4. Phân biệt ba khái niệm có liên quan nhưng không đồng nhất: **phạm vi truy cập (`Scope`)**, **liên kết (`Linkage`)** và **thời gian tồn tại (`Storage duration`)**, gắn với bố trí `.text`, `.rodata`, `.data`, `.bss`, Heap và Stack.
> 5. Sử dụng con trỏ đọc/ghi dữ liệu, truyền địa chỉ vào hàm và phân biệt các dạng kết hợp `const`, `volatile` với con trỏ.
> 6. Giải thích đúng bản chất và giới hạn của `volatile` (không bảo đảm tính nguyên tử, không thay thế Memory Barrier/Critical Section) và kiểm chứng sự khác biệt giữa `-O0` và `-O2` trên cửa sổ Disassembly.
> 7. Tính đúng địa chỉ thanh ghi từ `Peripheral Base Address + Register Offset` (RM0090), kiểm chứng cấu trúc ánh xạ thanh ghi theo chuẩn **C99/C11** bằng `sizeof`, `offsetof` và `_Static_assert`.
> 8. Thực hiện chính xác phép toán bit (`SET`, `CLEAR`, `TOGGLE`, `CHECK`, `MODIFY`) và cập nhật trường nhiều bit; tổ chức chương trình đa mô-đun `.h`/`.c` đúng quy chuẩn `extern` và Header Guard.

> [!NOTE] **Kiến thức cần có & Điều kiện tiên quyết (`Buổi 02` & `Buổi 03`)**
> - **Kế thừa từ Chương 01:** Kiến trúc lõi Cortex-M4, Ma trận Bus (`AHB1`/`APB1`/`APB2`), bản đồ bộ nhớ 4 GB (`Flash`, `SRAM`, `Peripheral Region`), khái niệm `Memory-Mapped I/O`, cơ chế khởi động và nguyên tắc bật Clock Gating (`RCC`) trước khi truy cập ngoại vi.
> - **Kỹ năng thực hành Buổi 01:** Đã biết tạo/mở project mẫu trên IDE (Keil MDK / STM32CubeIDE), thực hiện *Build*, *Download/Flash* và sử dụng *Debugger* cơ bản.
> - **Chuẩn bị cho chương sau:** Mọi biểu thức cấu hình thanh ghi từ **Chương 03 (GPIO)** đến **Chương 09** (như `GPIOA->MODER &= ~(3U << 12);`) đều xuất phát trực tiếp từ chương này.

---

## 2.1 Tổng quan lập trình C trong hệ thống nhúng và Bare-metal

### 2.1.1 Khái niệm Bare-metal, CMSIS-Core, CMSIS-Device và HAL

Trong lập trình hệ thống nhúng trên STM32F4, cần phân biệt chính xác bốn khái niệm sau:
- **Bare-metal:** Phương pháp tổ chức chương trình chạy trực tiếp trên phần cứng vi điều khiển mà **không có hệ điều hành (OS)** quản lý ứng dụng. Bare-metal không đồng nghĩa với việc cấm dùng thư viện hỗ trợ.
- **Lập trình mức thanh ghi (*Register-level*):** Cách tiếp cận cấu hình và điều khiển ngoại vi bằng cách đọc/ghi trực tiếp vào các thanh ghi chức năng của chip.
- **CMSIS (*Cortex Microcontroller Software Interface Standard*):** Là một hệ thống chuẩn gồm nhiều thành phần do **Arm** và các nhà sản xuất vi điều khiển triển khai (không nên hiểu chung rằng toàn bộ CMSIS đều do Arm và STMicroelectronics cùng cung cấp):
  - **CMSIS-Core** (`core_cm4.h`): Phần chuẩn hóa của **Arm** cho giao diện truy cập lõi Cortex-M (`SysTick`, `NVIC`, `SCB`).
  - **CMSIS-Device** (`stm32f407xx.h`): Phần triển khai dành riêng cho dòng vi điều khiển cụ thể (`STM32F407`), cung cấp sẵn địa chỉ cơ sở, cấu trúc `struct` và mặt nạ bit để truy cập thanh ghi — **đây không phải tầng trừu tượng hóa tương đương HAL**; khi dùng CMSIS-Device, người học vẫn đang lập trình trực tiếp trên thanh ghi.
- **HAL (*Hardware Abstraction Layer*):** Thư viện trừu tượng hóa ngoại vi mức cao (`stm32f4xx_hal.h`) do **STMicroelectronics** cung cấp, đóng gói chuỗi thao tác thanh ghi thành các hàm API thuận tiện cho phát triển ứng dụng.

<div align="center">

![So sánh kiến trúc chương trình có hệ điều hành và kiến trúc Bare-metal](images/ch02/fig_2_1_baremetal_vs_os.png)

*Hình 2.1 – So sánh khái quát kiến trúc chương trình có hệ điều hành (OS/Driver) và kiến trúc Bare-metal trên STM32F407.*

</div>

Lập trình mức thanh ghi trên nền Bare-metal giúp kiểm soát rõ ràng từng thao tác phần cứng và đối chiếu trực tiếp với tài liệu RM0090. Tuy nhiên, lập trình trực tiếp **không mặc nhiên bảo đảm** mọi lệnh đều thực thi trong 1 chu kỳ máy: thời gian thực thi thực tế phụ thuộc vào chuỗi lệnh máy sinh ra, tốc độ bus, *Flash Wait States*, phân xử Bus Matrix và đặc tính ngoại vi.

### 2.1.2 Liên hệ kiến trúc: Mô hình 8051 cổ điển và STM32F407

Bảng 2.1 chỉ nhằm liên hệ nhanh sự khác biệt về **cơ chế địa chỉ hóa và cách truy cập thanh ghi** khi chuyển từ mô hình **8051 cổ điển** sang STM32F407 *(không đại diện cho mọi biến thể 8051 mở rộng về sau)*:

| Tiêu chí liên hệ | Mô hình 8051 cổ điển | STM32F407 (ARM Cortex-M4, 32-bit) |
|:---|:---|:---|
| **Không gian địa chỉ** | Tách biệt RAM nội, ROM và vùng thanh ghi SFR (`0x80–0xFF`). | **Không gian địa chỉ phẳng 4 GB (Memory-Mapped I/O):** Bộ nhớ và thanh ghi ngoại vi dùng chung không gian 32-bit. |
| **Truy cập Port I/O** | Một thanh ghi 8-bit đại diện trực tiếp cho Port (ví dụ `P0 = 0xFF;`). | Mỗi cổng GPIO gồm **10 thanh ghi 32-bit** (`MODER`, `ODR`, `BSRR`...) truy cập qua con trỏ cấu trúc (`GPIOA->ODR`). |
| **Cấp xung ngoại vi** | Ngoại vi cơ bản hoạt động theo cấu trúc bus đơn giản của mô hình cổ điển. | **Cơ chế Clock Gating:** Sau Reset, hầu hết ngoại vi bị tắt xung nhịp; phải bật bit tương ứng trong `RCC` trước khi truy cập thanh ghi. |

*Bảng 2.1 – Liên hệ cơ chế địa chỉ hóa và truy cập thanh ghi giữa mô hình 8051 cổ điển và STM32F407.*

---

## 2.2 Cơ sở ngôn ngữ C phục vụ lập trình nhúng

### 2.2.1 Biến, hằng, tiền xử lý và kiểu liệt kê `enum`

Một chương trình C nhúng sử dụng phối hợp `#define`, `const`, `enum` và `static` để biểu diễn hằng số, trạng thái hệ thống và kiểm soát phạm vi dữ liệu (Bảng 2.2):

| Thành phần | Bản chất | Đặc điểm trong lập trình nhúng |
|:---|:---|:---|
| **`#define`** | Macro tiền xử lý | Thay thế văn bản trước khi biên dịch, **không có kiểu dữ liệu riêng**. |
| **`const`** | Bộ chỉ định kiểu | Hạn chế việc sửa đổi đối tượng thông qua biểu thức truy cập tương ứng. |
| **`enum`** | Kiểu liệt kê | Tập hợp các hằng nguyên có tên; rất phù hợp biểu diễn **trạng thái FSM** và chế độ hoạt động. |
| **`static`** | Bộ chỉ định lưu trữ / liên kết | Ý nghĩa phụ thuộc vị trí khai báo (trong hàm hay ngoài hàm, xem Mục 2.4). |

*Bảng 2.2 – Phân biệt bốn thành phần khai báo thường gặp trong C nhúng.*

```c
#include <stdint.h>
#include <stdbool.h>

#define LED1_PIN       6U           /* Macro tiền xử lý */
const uint32_t MAX_BLINK = 10U;     /* Biến hằng chỉ đọc, có kiểm tra kiểu */

/* Ví dụ ngắn dùng enum biểu diễn trạng thái FSM (sẽ dùng ở Chương 09) */
typedef enum {
    SYS_STOP      = 0U,
    SYS_RUN_MODE1 = 1U,
    SYS_RUN_MODE2 = 2U
} SystemState_t;
```

### 2.2.2 Các nhóm toán tử và quy tắc dịch bit an toàn

Cần phân biệt rành mạch **toán tử logic** (`&&`, `||`, `!`) với **toán tử thao tác từng bit** (`&`, `|`, `^`, `~`, `<<`, `>>`):

| Nhóm toán tử | Ký hiệu | Ứng dụng trong lập trình thanh ghi |
|:---|:---:|:---|
| **Số học** | `+`, `-`, `*`, `/`, `%` | Tính vị trí bit (`pin * 2U`), tính hệ số chia `PSC`/`ARR`. |
| **So sánh** | `==`, `!=`, `>`, `<`, `>=`, `<=` | Kiểm tra cờ trạng thái hoặc ngưỡng đo. |
| **Logic** | `&&`, `\|\|`, `!` | Ghép điều kiện rẽ nhánh (`if (btn_ok && led_en)`). |
| **Thao tác bit** | `&`, `\|`, `^`, `~` | Lọc bit (`&`), đặt bit (`\|`), đảo bit (`^`), đảo mặt nạ (`~`). |
| **Dịch bit** | `<<`, `>>` | Dịch bit hoặc mặt nạ đến đúng vị trí trường bit (`3U << 12U`, `1UL << 6U`). |
| **Gán kết hợp** | `+=`, `-=`, `\|=`, `&=`, `^=` | Cập nhật biến hoặc thanh ghi ngắn gọn (`reg \|= mask;`). |

*Bảng 2.3 – Các nhóm toán tử cốt lõi trong ngôn ngữ C nhúng.*

> [!WARNING] **Quy tắc phép dịch bit và lỗi ưu tiên toán tử:**
> - **Luôn dùng kiểu không dấu (`U`, `UL`) khi dịch bit tạo mặt nạ:** Trong chuẩn C, phép dịch trái `<<` trên **số nguyên có dấu** có thể dẫn đến **hành vi không xác định (*Undefined Behavior*)** nếu giá trị dịch tràn vào hoặc vượt quá bit dấu; phép dịch phải `>>` trên số có dấu âm cũng phụ thuộc vào trình biên dịch. Vì vậy các biểu thức mặt nạ bắt buộc viết bằng kiểu không dấu như `3U << 12U` hoặc `1UL << 6U`.
> - **Nhầm `=` với `==` và thiếu ngoặc khi kiểm tra bit:** `!=` và `==` có độ ưu tiên cao hơn `&`, nên bắt buộc viết `if ((reg & mask) != 0U)`.

### 2.2.3 Cấu trúc điều khiển, hàm và mảng

Trong lập trình nhúng, tham số truyền vào hàm C mặc định tuân theo cơ chế **truyền tham trị (*Pass-by-Value*)**: hàm nhận một bản sao giá trị của đối số, các biến cục bộ bên trong hàm chỉ tồn tại trong lần thực thi đó, và kết quả được trả ra qua `return`. Khi muốn hàm sửa trực tiếp biến gốc hoặc thanh ghi, ta truyền địa chỉ qua con trỏ (Mục 2.5).

```c
/* Ví dụ truyền tham trị, biến cục bộ và giá trị trả về */
uint32_t Calculate_Sum(uint32_t a, uint32_t b) {
    uint32_t sum = a + b;           /* Biến cục bộ, phạm vi chỉ trong hàm này */
    return sum;                     /* Trả về bản sao giá trị cho nơi gọi */
}

/* Ví dụ mảng và vòng lặp duyệt trạng thái */
static uint8_t s_led_pattern[4] = {0U, 1U, 1U, 0U};

uint32_t Count_Active_Leds(void) {
    uint32_t total = 0U;
    for (uint8_t i = 0U; i < 4U; i++) {
        if (s_led_pattern[i] != 0U) {
            total++;
        }
    }
    return total;
}
```

---

## 2.3 Kiểu dữ liệu và biểu diễn dữ liệu

### 2.3.1 Kiểu số nguyên kích thước cố định (`<stdint.h>`) và `<stdbool.h>`

Trong chuẩn C truyền thống, độ rộng của `int`, `short`, `long` phụ thuộc nền tảng và trình biên dịch. Khi làm việc với thanh ghi 32-bit hay bộ đếm Timer 16-bit, thư viện `<stdint.h>` (**C99**), `<stddef.h>` và `<stdbool.h>` cung cấp các kiểu tường minh:

| Kiểu dữ liệu chuẩn | Kích thước | Dấu | Miền giá trị | Ứng dụng tiêu biểu trên STM32F407 |
|:---:|:---:|:---:|:---:|:---|
| `bool` (`<stdbool.h>`) | 1 byte | Logic | `false` (`0`), `true` (`1`) | Trạng thái nút nhấn, cờ báo sự kiện. |
| `uint8_t` | 8 bit | Không dấu | $0$ đến $255$ | Bộ đệm byte, chỉ số chân `0..15`. |
| `int8_t` | 8 bit | Có dấu | $-128$ đến $+127$ | Độ lệch hoặc sai số dải hẹp. |
| `uint16_t` | 16 bit | Không dấu | $0$ đến $65\,535$ | Thanh ghi Timer 16-bit (`PSC`, `ARR`), mặt nạ 16 chân. |
| `int16_t` | 16 bit | Có dấu | $-32\,768$ đến $+32\,767$ | Giá trị bước điều chỉnh có dấu (ví dụ `fade_step`). |
| `uint32_t` | 32 bit | Không dấu | $0$ đến $4\,294\,967\,295$ | Thanh ghi ngoại vi 32-bit, địa chỉ bộ nhớ, `uwTick`. |
| `int32_t` | 32 bit | Có dấu | $-2\,147\,483\,648$ đến $+2\,147\,483\,647$ | Giá trị chênh lệch hoặc tính toán có dấu dải rộng. |
| `uint64_t` | 64 bit | Không dấu | $0$ đến $\approx 1{,}84 \times 10^{19}$ | Bộ đếm thời gian dài hoặc giá trị trung gian chống tràn phép nhân. |

*Bảng 2.4 – Các kiểu dữ liệu chuẩn `<stdint.h>` và `<stdbool.h>` dùng trong lập trình STM32F407.*

> [!TIP] **Lưu ý chọn kiểu dữ liệu:**
> - Kiểu `uint32_t` có độ rộng đúng 32 bit nếu kiểu này được triển khai trên nền tảng đang dùng (trên STM32F407 luôn có sẵn).
> - **`size_t`** dùng để biểu diễn kích thước đối tượng (kết quả của `sizeof`), **không đồng nhất với `uint32_t`** về mặt ngữ nghĩa chuẩn C.
> - **Không nên mặc định** mọi biến đếm hoặc biến chỉ số đều phải dùng `uint32_t`; chọn kiểu phù hợp với dải giá trị và mục đích sử dụng.

### 2.3.2 Thứ tự byte Little-Endian

Mỗi chữ số thập lục phân (Hex) tương ứng 4 bit nhị phân; một giá trị 32-bit gồm 8 chữ số Hex (4 byte). Lõi ARM Cortex-M4 trên STM32F407 vận hành theo chuẩn **Little-Endian**: **byte có trọng số thấp nhất (LSB) được lưu tại ô nhớ có địa chỉ nhỏ nhất**.

```c
uint32_t value = 0x12345678U;
```

<div align="center">

![Biểu diễn biến uint32_t trong bộ nhớ Little-Endian trên Cortex-M4 và cửa sổ Memory Debugger](images/ch02/fig_2_2_little_endian_uint32.png)

*Hình 2.2 – Biểu diễn biến `uint32_t value = 0x12345678U;` trên 4 byte liên tiếp theo chuẩn Little-Endian của lõi Cortex-M4 và góc nhìn tương ứng trên cửa sổ Memory của Debugger.*

</div>

> [!IMPORTANT] **Không nhầm thứ tự byte với thứ tự bit:**
> **Little-Endian chỉ mô tả thứ tự sắp xếp các byte trong bộ nhớ** (`0x78` nằm ở địa chỉ thấp nhất `&value`), **không có nghĩa là thứ tự các bit bên trong một byte bị đảo ngược** (`0x78` vẫn là `0b01111000` với bit `7` là MSB và bit `0` là LSB của byte đó).

---

## 2.4 Biến và tổ chức bộ nhớ

Để hiểu chính xác cách bố trí biến trong STM32F407, cần phân biệt **ba khái niệm có liên quan nhưng không đồng nhất**:
- **Scope (*Phạm vi truy cập*):** Vùng mã nguồn mà tên biến có thể được nhìn thấy và sử dụng (trong một khối `{ }`, trong một tệp `.c`, hay toàn chương trình).
- **Linkage (*Liên kết*):** Khả năng một tên định danh được tham chiếu từ các phạm vi hoặc các đơn vị biên dịch (`.c`) khác nhau (*No linkage*, *Internal linkage* với `static` cấp file, *External linkage* với biến toàn cục/`extern`).
- **Storage duration (*Thời gian tồn tại*):** Khoảng thời gian đối tượng được cấp phát và giữ giá trị khi chương trình chạy (*Automatic* hay *Static*).

| Cách khai báo biến | Scope | Linkage | Storage duration | Vị trí lưu trữ thường gặp |
|:---|:---|:---|:---|:---|
| **Biến toàn cục (`global`)** | Từ nơi khai báo trở đi | External (chia sẻ được qua `extern`) | Static (toàn thời gian chạy) | SRAM: `.data` (≠ 0) hoặc `.bss` (= 0) |
| **Biến cục bộ (`local`)** | Trong khối `{ }` | None | Automatic (trong lần gọi khối) | Thường trên **Stack** hoặc **thanh ghi CPU** |
| **Biến cục bộ `static`** | Trong khối `{ }` | None | Static (giữ giá trị giữa các lần gọi) | SRAM: `.data` hoặc `.bss` |
| **Biến toàn cục `static`** | Trong tệp `.c` chứa nó | Internal (không `extern` được) | Static (toàn thời gian chạy) | SRAM: `.data` hoặc `.bss` |
| **Biến hằng `const`** | Tùy vị trí khai báo | Tùy vị trí / `static` | Tùy vị trí khai báo | Xem lưu ý bên dưới |

*Bảng 2.5 – Phân biệt Scope, Linkage, Storage duration và vị trí lưu trữ của biến trong C nhúng.*

> [!NOTE] **Thận trọng về vị trí lưu trữ của `const` và biến cục bộ:**
> - **Biến `const`:** Biến `const` ở phạm vi file *có thể* được đặt trong vùng chỉ đọc (`.rodata` trên Flash) tùy *Linker Script* và cấu hình biên dịch; còn biến `const` cục bộ có thể nằm trong thanh ghi CPU, trên Stack hoặc bị tối ưu hóa bỏ qua. **`const` không đồng nghĩa với việc đối tượng chắc chắn nằm trong Flash.**
> - **Biến cục bộ:** Có thể được giữ ngay trong thanh ghi CPU (`R0–R12`) thay vì đẩy lên Stack nếu không cần lấy địa chỉ `&x`.

Bản đồ phân vùng bộ nhớ điển hình của chương trình nhúng trên STM32F407 được minh họa ở **Hình 2.3**:
- **Flash** chứa mã chương trình (`.text`), hằng số chỉ đọc (`.rodata`) và bản sao giá trị khởi tạo ban đầu của vùng `.data`.
- Khi khởi động (sau Reset), mã khởi động sao chép giá trị khởi tạo của **`.data`** từ Flash sang SRAM và xóa vùng **`.bss`** về `0`.
- **Heap và Stack** là các vùng bố trí trong SRAM theo *Linker Script* (không phải phân vùng phần cứng cố định độc lập với cách tổ chức bộ nhớ của chương trình).

<div align="center">

![Mô hình bố trí các phân vùng bộ nhớ Flash, SRAM và Ngoại vi trên STM32F407](images/ch02/fig_2_3_memory_layout_stm32f4.png)

*Hình 2.3 – Mô hình bố trí điển hình các phân vùng bộ nhớ chương trình trên STM32F407: Flash (`.text`, `.rodata`), SRAM (`.data`, `.bss`, Heap, Stack) và vùng thanh ghi ngoại vi.*

</div>

---

## 2.5 Con trỏ và địa chỉ bộ nhớ

Con trỏ (*Pointer*) là nền tảng trực tiếp của cơ chế truy cập thanh ghi. Xét theo 5 bước trên biến thông thường:
1. **Lấy địa chỉ (`&`):** Với `uint32_t x = 10U;`, toán tử `&x` trả về địa chỉ ô nhớ bắt đầu của `x`.
2. **Khai báo con trỏ:** `uint32_t *ptr = &x;` khai báo `ptr` là con trỏ trỏ tới đối tượng kiểu `uint32_t` (kích thước truy xuất 4 byte). *Trong môi trường biên dịch ARM 32-bit sử dụng cho STM32F407, con trỏ dữ liệu thông thường có kích thước **4 byte**.*
3. **Phân biệt `ptr`, `&ptr` và `*ptr`:**

| Biểu thức | Ý nghĩa chính xác | Ví dụ minh họa (theo Hình 2.4) |
|:---:|:---|:---|
| **`ptr`** | Giá trị **địa chỉ đích** đang lưu bên trong `ptr` | `0x2000 0004` (địa chỉ của `x`) |
| **`&ptr`** | Địa chỉ của **chính biến con trỏ `ptr`** | `0x2000 000C` |
| **`*ptr`** | **Nội dung đối tượng** tại địa chỉ mà `ptr` trỏ tới | `10` (giá trị của `x`) |

*Bảng 2.6 – Phân biệt ba biểu thức cơ bản khi thao tác với con trỏ.*

4. **Phân biệt thay đổi dữ liệu (`*ptr = 25U;`) và chuyển hướng con trỏ (`ptr = &y;`)** (**Hình 2.4** — các địa chỉ `0x2000 0004..0x2000 000C` chỉ mang tính minh họa).
5. **Truyền tham trị vs truyền con trỏ vào hàm:** Truyền con trỏ cho phép hàm con tác động trực tiếp lên ô nhớ gốc của nơi gọi. Các dạng kết hợp `const` / `volatile` với con trỏ được tổng hợp chi tiết ở Bảng 2.7 (Mục 2.6.3).

<div align="center">

![Nguyên lý biến con trỏ trong bộ nhớ SRAM, phép gán và truyền con trỏ vào hàm](images/ch02/fig_2_4_pointer_memory_basics.png)

*Hình 2.4 – Nguyên lý biến con trỏ trên SRAM minh họa (A), phân biệt `*ptr = 25` với `ptr = &y` (B), và truyền con trỏ vào hàm để tác động lên ô nhớ gốc (C).*

</div>

```c
void Set_Value(uint32_t value) { value = 100U; }          /* Truyền tham trị: không đổi biến gốc */
void Set_Value_By_Pointer(uint32_t *pVal) { *pVal = 100U; } /* Truyền con trỏ: sửa trực tiếp biến gốc */
```

---

## 2.6 Từ khóa `volatile`, `const` và truy cập bộ nhớ

### 2.6.1 Bản chất và ba giới hạn của `volatile`

Trong ngôn ngữ C, **`volatile`** yêu cầu trình biên dịch thực hiện các truy cập đọc/ghi cần thiết đến đối tượng `volatile` theo quy tắc của ngôn ngữ và môi trường triển khai (không tự ý loại bỏ, gộp hoặc giữ giá trị cũ trong thanh ghi CPU). Tuy nhiên, cần nắm rõ **ba giới hạn quan trọng**:
1. `volatile` yêu cầu trình biên dịch bảo toàn các truy cập quan sát được đến đối tượng `volatile`, nhưng **không bảo đảm mọi hoạt động truy cập bộ nhớ trong toàn hệ thống đều được đồng bộ tuyệt đối**.
2. `volatile` **không bảo đảm tính nguyên tử (*atomicity*)**: phép toán `counter++` hay `reg |= mask` vẫn là chuỗi *đọc – sửa – ghi* nhiều bước và vẫn có thể bị ngắt xen ngang làm hỏng dữ liệu.
3. `volatile` **không thay thế Memory Barrier (`__DSB()`, `__DMB()`), cơ chế đồng bộ hay Critical Section** khi bài toán yêu cầu.

Đặc biệt, cần phân biệt hai vấn đề hoàn toàn khác nhau: **(a)** trình biên dịch có bảo toàn thao tác truy cập `volatile` khi sinh mã máy hay không, và **(b)** CPU cùng hệ thống bus có thực hiện đúng thứ tự quan sát phần cứng theo yêu cầu hay không.

Ba tình huống dùng `volatile` trên STM32: **(1)** Thanh ghi ngoại vi (*Memory-Mapped I/O*); **(2)** Biến cờ chia sẻ giữa ISR và `main()`; **(3)** Dữ liệu chia sẻ với DMA/tác vụ khác (vẫn cần kèm đồng bộ nếu có thao tác đọc–sửa–ghi).

### 2.6.2 Ví dụ phân tích tối ưu hóa (`-O0` và `-O2`) và Disassembly

```c
/* Phiên bản A: KHÔNG có volatile */
uint8_t flag_normal = 0U;
void Wait_Normal(void) {
    while (flag_normal == 0U) { }
}

/* Phiên bản B: CÓ từ khóa volatile */
volatile uint8_t flag_vol = 0U;
void Wait_Volatile(void) {
    while (flag_vol == 0U) { }
}
```

Khi biên dịch ở mức tối ưu `-O2`, hàm `Wait_Normal()` có thể bị tối ưu hóa thành việc chỉ đọc `flag_normal` **một lần** trước vòng lặp rồi nhảy quẩn vô hạn; trong khi `Wait_Volatile()` giữ lệnh đọc lại từ bộ nhớ ở mỗi vòng lặp.

> [!NOTE] **Lưu ý khi quan sát Disassembly trên Debugger:**
> Mã Assembly minh họa (như `LDRB R0, [R1]`) chỉ là **một khả năng** mà trình biên dịch có thể tạo ra; mã thực tế phụ thuộc trình biên dịch, phiên bản và mức tối ưu. Khi thực hành, sinh viên cần tập trung kiểm tra 4 điểm: **(1)** số lần đọc biến; **(2)** lệnh đọc có nằm trong vòng lặp hay không; **(3)** sự khác biệt giữa `-O0` và `-O2`; **(4)** giải thích vai trò của `volatile`.

### 2.6.3 Kết hợp `const`, `volatile` và con trỏ

`const` và `volatile` là **hai thuộc tính độc lập**: `const` hạn chế sửa đổi đối tượng qua biểu thức truy cập tương ứng (*không bảo đảm dữ liệu phần cứng không bao giờ thay đổi*); `volatile` yêu cầu bảo toàn truy cập theo quy tắc `volatile`. Quy tắc đọc nhanh là đọc **từ tên biến sang trái**:

| Cách khai báo | Ý nghĩa chính xác | Trường hợp áp dụng trong CMSIS / Driver |
|:---|:---|:---|
| `uint32_t *p` | Con trỏ thay đổi được địa chỉ; dữ liệu đích đọc/ghi được | Con trỏ làm việc với biến/mảng RAM thông thường. |
| `const uint32_t *p` | Không sửa dữ liệu đích thông qua `p` | Truyền mảng hằng / bảng tra cứu vào hàm chỉ đọc. |
| `uint32_t * const p` | Địa chỉ lưu trong `p` cố định; dữ liệu đích thay đổi được | Con trỏ cố định gắn với một bộ đệm RAM duy nhất. |
| `volatile uint32_t *p` | Dữ liệu đích là `volatile`; `p` có thể đổi địa chỉ trỏ | Con trỏ duyệt qua nhiều thanh ghi ngoại vi liên tiếp. |
| `volatile uint32_t * const p` | **Địa chỉ `p` cố định** và **dữ liệu đích là `volatile`** | Gắn cố định con trỏ vào đúng địa chỉ một thanh ghi phần cứng. |

*Bảng 2.7 – Phân biệt năm dạng khai báo kết hợp `const`, `volatile` và con trỏ.*

---

## 2.7 Truy cập thanh ghi bằng con trỏ địa chỉ tuyệt đối

Mỗi thanh ghi ngoại vi của STM32F407 có địa chỉ vật lý cố định theo bảng *Memory Map* của RM0090 (ví dụ `GPIOA_ODR` tại `0x4002 0014`). Để thao tác trực tiếp bằng C, ta ép hằng số địa chỉ thành con trỏ `volatile uint32_t *` (**Hình 2.5**):

<div align="center">

![Từ hằng số địa chỉ đến điều khiển chân phần cứng bằng con trỏ ép kiểu](images/ch02/fig_2_5_pointer_to_hardware_reg.png)

*Hình 2.5 – Quy trình chuyển hằng địa chỉ `0x4002 0014` thành con trỏ `volatile uint32_t *` để thao tác thanh ghi `GPIOA_ODR`.*

</div>

```c
#define GPIOA_ODR_ADDR   (0x40020014UL)
volatile uint32_t * const pGPIOA_ODR = (volatile uint32_t *)GPIOA_ODR_ADDR;

/* Đọc – sửa – ghi (Read-Modify-Write) trên ODR */
*pGPIOA_ODR |= (1UL << 6);

/* So sánh: Ghi trực tiếp SET không cần Read-Modify-Write qua BSRR (0x4002 0018) */
GPIOA->BSRR = (1U << 6);
```

> [!WARNING] **Bốn điều kiện bắt buộc khi ép kiểu địa chỉ nguyên thành con trỏ:**
> Phép ép kiểu `(volatile uint32_t *)0x40020014UL` là **cách triển khai đặc thù của môi trường vi điều khiển**, không phải phép chuyển đổi địa chỉ khả chuyển tuyệt đối giữa mọi nền tảng C. Khi sử dụng phải bảo đảm: **(1)** Địa chỉ tra chính xác từ **Reference Manual**; **(2)** Đúng vùng địa chỉ ngoại vi hợp lệ; **(3)** Kiểu con trỏ khớp độ rộng thanh ghi (`32-bit` / `16-bit`); **(4)** Đã bật **Clock Gating** trong `RCC` trước khi truy cập ngoại vi. Ngoài ra, thao tác `ODR |= mask` là *Read–Modify–Write* (dễ xung đột nếu nhiều luồng cùng sửa `ODR`), nên với GPIO ta ưu tiên `BSRR` khi cần SET/RESET độc lập từng chân.

---

## 2.8 Ánh xạ thanh ghi bằng cấu trúc `struct` và CMSIS-Device

Chuẩn **CMSIS-Device** (`stm32f407xx.h`) đóng gói các thanh ghi của một ngoại vi vào một `struct` trong C và ánh xạ lên địa chỉ cơ sở phần cứng. Trong biểu thức `GPIOA->ODR`: `struct` là kiểu bản ghi của C, `GPIO_TypeDef` là định nghĩa của CMSIS-Device, `GPIOA` là macro con trỏ `((GPIO_TypeDef *)GPIOA_BASE)`, và `->` truy cập thành viên qua con trỏ.

### 2.8.1 Cấu trúc GPIO và kiểm chứng tĩnh bằng `offsetof` / `_Static_assert`

Theo RM0090 Rev 21 (Chương 8, Bảng 40), 10 thanh ghi của cổng GPIO rộng 32 bit và nằm liên tiếp cách đều `+0x04` byte (`0x00` đến `0x24`, **Hình 2.6**). Ta đặt tiền tố `MY_` để minh họa mà không trùng tên trong `stm32f4xx.h`, đồng thời kiểm chứng tĩnh theo **chuẩn C11** (`_Static_assert` và `offsetof`):

<div align="center">

![Ánh xạ cấu trúc GPIO_TypeDef lên không gian địa chỉ thanh ghi GPIOA](images/ch02/fig_2_6_gpio_struct_memory_map.png)

*Hình 2.6 – Ánh xạ từng thành viên của cấu trúc thanh ghi GPIO lên không gian địa chỉ của `GPIOA` (`0x4002 0000` – `0x4002 0024`) theo RM0090.*

</div>

```c
#include <stddef.h>
#include <stdint.h>

typedef struct {
    volatile uint32_t MODER;    /* Offset: 0x00 */
    volatile uint32_t OTYPER;   /* Offset: 0x04 */
    volatile uint32_t OSPEEDR;  /* Offset: 0x08 */
    volatile uint32_t PUPDR;    /* Offset: 0x0C */
    volatile uint32_t IDR;      /* Offset: 0x10 */
    volatile uint32_t ODR;      /* Offset: 0x14 */
    volatile uint32_t BSRR;     /* Offset: 0x18 */
    volatile uint32_t LCKR;     /* Offset: 0x1C */
    volatile uint32_t AFR[2];   /* Offset: 0x20 - 0x24 */
} MY_GPIO_TypeDef;

_Static_assert(offsetof(MY_GPIO_TypeDef, MODER) == 0x00U, "Sai offset MODER!");
_Static_assert(offsetof(MY_GPIO_TypeDef, BSRR)  == 0x18U, "Sai offset BSRR!");
_Static_assert(sizeof(MY_GPIO_TypeDef)          == 0x28U, "Sai kich thuoc GPIO!");

#define MY_GPIOA  ((MY_GPIO_TypeDef *)0x40020000UL)
```

> [!NOTE] **Ý nghĩa `volatile` trên từng thành viên thanh ghi:**
> Từ khóa `volatile` đặt trên từng thành viên (`MODER`, `ODR`, `BSRR`...) nhằm bảo đảm trình biên dịch không bỏ qua hoặc gộp các lần truy cập phần cứng, **không phải** để bảo đảm mọi phép toán trên thanh ghi là nguyên tử.

### 2.8.2 Trường `Reserved` và Padding của Compiler

Trên khối `RCC` (`0x4002 3800`, **Hình 2.7**), giữa các thanh ghi có vùng địa chỉ trống. Cần phân biệt **Padding của Compiler** (byte đệm ẩn do compiler chèn để căn chỉnh kiểu khác kích thước) với **trường `Reserved` khai báo tường minh** (`RESERVED0`, `RESERVED1[2]`) nhằm giữ đúng địa chỉ của các thành viên phía sau.

> [!CAUTION] **Cảnh báo vùng `Reserved`:**
> Trường `Reserved` trong cấu trúc chỉ nhằm giữ đúng vị trí địa chỉ của các thành viên phía sau. **Tuyệt đối không được xem đây là thanh ghi có thể truy cập hoặc vùng nhớ dùng tự do để đọc/ghi.**

<div align="center">

![Vai trò trường Reserved trong cấu trúc ánh xạ thanh ghi RCC](images/ch02/fig_2_7_rcc_padding_memory_map.png)

*Hình 2.7 – Bản đồ thanh ghi khối RCC (`0x4002 3800` – `0x4002 3830`) minh họa vai trò trường `RESERVED0` và `RESERVED1[2]` để căn chỉnh đúng độ lệch `+0x30` của `RCC_AHB1ENR`.*

</div>

```c
typedef struct {
    volatile uint32_t CR;            /* Offset: 0x00 */
    volatile uint32_t PLLCFGR;       /* Offset: 0x04 */
    volatile uint32_t CFGR;          /* Offset: 0x08 */
    volatile uint32_t CIR;           /* Offset: 0x0C */
    volatile uint32_t AHB1RSTR;      /* Offset: 0x10 */
    volatile uint32_t AHB2RSTR;      /* Offset: 0x14 */
    volatile uint32_t AHB3RSTR;      /* Offset: 0x18 */
    uint32_t RESERVED0;              /* Offset: 0x1C */
    volatile uint32_t APB1RSTR;      /* Offset: 0x20 */
    volatile uint32_t APB2RSTR;      /* Offset: 0x24 */
    uint32_t RESERVED1[2];           /* Offset: 0x28 - 0x2C */
    volatile uint32_t AHB1ENR;       /* Offset: 0x30 */
} MY_RCC_TypeDef;

_Static_assert(offsetof(MY_RCC_TypeDef, AHB1ENR) == 0x30U, "Sai offset RCC_AHB1ENR!");
```

### 2.8.3 Cơ chế giải mã toán tử mũi tên `->`

Khi viết `GPIOA->ODR`, **trình biên dịch xác định Offset của thành viên theo bố trí cấu trúc và tạo mã máy để truy cập địa chỉ tương ứng** (`0x4002 0000 + 0x14 = 0x4002 0014`) qua bus AHB1 (**Hình 2.8**), không phải tìm chuỗi tên `"ODR"` và không nhất thiết thực hiện một phép cộng địa chỉ lúc chương trình đang chạy.

<div align="center">

![Cơ chế giải mã địa chỉ của toán tử mũi tên trong CMSIS](images/ch02/fig_2_8_pointer_arrow_decode.png)

*Hình 2.8 – Cơ chế giải mã địa chỉ của toán tử mũi tên (`->`) từ mã nguồn C chuẩn CMSIS-Device xuống lệnh đọc/ghi thanh ghi phần cứng trên bus AHB1.*

</div>

---

## 2.9 Tính toán địa chỉ Base Address và Offset

Khi tra cứu **RM0090 Rev 21**, cần phân biệt rành mạch bốn khái niệm: **Bus Base Address**, **Peripheral Base Address**, **Register Offset** và **Register Address** (không dùng lẫn *Bus Offset* với *Register Offset*):

$$\text{Register Address} = \text{Peripheral Base Address} + \text{Register Offset}$$

Ví dụ: `GPIOA` có `Peripheral Base Address = 0x4002 0000` (nằm trên bus `AHB1` có `Bus Base Address = 0x4002 0000`, độ lệch trên bus `+0x0000`) và `ODR` có `Register Offset = 0x14` → `Register Address = 0x4002 0014` (**Hình 2.9**).

<div align="center">

![Phóng to 4 cấp bản đồ địa chỉ ngoại vi STM32F407 từ không gian nhớ 4 GB đến RCC và GPIOA](images/ch02/fig_2_9_periph_address_hierarchy.png)

*Hình 2.9 – Phóng to 4 tầng bản đồ bộ nhớ STM32F407 (RM0090): Không gian 4 GB → vùng `Peripherals` → trục bus `AHB1` → bảng thanh ghi chi tiết của `RCC` (`0x4002 3800`) và `GPIOA` (`0x4002 0000`).*

</div>

| Trục Bus | Bus Base Address | Ngoại vi | Độ lệch trên Bus | Peripheral Base Address |
|:---:|:---:|:---:|:---:|:---:|
| **AHB1** | `0x4002 0000` | **GPIOA** | `+ 0x0000` | **`0x4002 0000`** |
| **AHB1** | `0x4002 0000` | **GPIOB** | `+ 0x0400` | **`0x4002 0400`** |
| **AHB1** | `0x4002 0000` | **GPIOC** | `+ 0x0800` | **`0x4002 0800`** |
| **AHB1** | `0x4002 0000` | **GPIOD** | `+ 0x0C00` | **`0x4002 0C00`** |
| **AHB1** | `0x4002 0000` | **GPIOE** | `+ 0x1000` | **`0x4002 1000`** |
| **AHB1** | `0x4002 0000` | **RCC**   | `+ 0x3800` | **`0x4002 3800`** |
| **APB1** | `0x4000 0000` | **TIM2**  | `+ 0x0000` | **`0x4000 0000`** |
| **APB1** | `0x4000 0000` | **USART2**| `+ 0x4400` | **`0x4000 4400`** |
| **APB2** | `0x4001 0000` | **TIM1**  | `+ 0x0000` | **`0x4001 0000`** |
| **APB2** | `0x4001 0000` | **USART1**| `+ 0x1000` | **`0x4001 1000`** |
| **APB2** | `0x4001 0000` | **ADC1**  | `+ 0x2000` | **`0x4001 2000`** |

*Bảng 2.8 – Tra cứu nhanh Peripheral Base Address theo RM0090 Rev 21 *(các dòng `USART1/2`, `ADC1` chỉ nhằm minh họa cách tra cứu địa chỉ, không thuộc nội dung lập trình của học phần này).*

---

## 2.10 Các phép toán bit và thao tác trường bit (Bit Field)

### 2.10.1 Năm phép thao tác bit chuẩn

| STT | Phép thao tác | Cú pháp chuẩn C (kiểu không dấu) | Mục đích & Ví dụ áp dụng |
|:-:|:---|:---|:---|
| **a** | **SET** *(đặt bit thành `1`)* | `reg \|= (1U << bit);` | Bật xung `GPIOA`: `RCC->AHB1ENR \|= (1U << 0);` |
| **b** | **CLEAR** *(đặt bit thành `0`)* | `reg &= ~(1U << bit);` | Chọn Push-Pull `PA6`: `GPIOA->OTYPER &= ~(1U << 6);` |
| **c** | **TOGGLE** *(đảo trạng thái bit)* | `reg ^= (1U << bit);` | Đảo bit trong ví dụ đơn giản: `GPIOA->ODR ^= (1U << 6);` |
| **d** | **CHECK** *(kiểm tra trạng thái bit)* | `if ((reg & (1U << bit)) != 0U)` | Đọc `PA0`: `if ((GPIOA->IDR & (1U << 0)) != 0U)` |
| **e** | **MODIFY** *(cập nhật trường nhiều bit)* | `reg = (reg & ~(mask << pos)) \| ((val & mask) << pos);` | Xóa trường cũ rồi nạp giá trị mới trong cùng biểu thức |

*Bảng 2.9 – Năm phép thao tác bit và trường bit nền tảng dùng xuyên suốt giáo trình.*

> [!CAUTION] **Giới hạn của `|=` và `^=` trên thanh ghi phần cứng:**
> Trên thanh ghi phần cứng thông thường, `reg ^= mask` và `reg |= mask` là thao tác **Read–Modify–Write**, không phải lúc nào cũng an toàn nếu có ngắt xen ngang hoặc với thanh ghi có cơ chế xóa cờ đặc biệt:
> - **Thanh ghi `W1C` (`EXTI->PR`, Chương 05):** Bắt buộc gán trực tiếp `EXTI->PR = (1U << 3);`, **không dùng `EXTI->PR |= (1U << 3);`** vì có thể xóa nhầm cờ ngắt đang chờ khác.
> - **Thanh ghi `BSRR` (Chương 03):** Dùng `GPIOA->BSRR = (1U << 6);` để đặt/xóa chân độc lập bằng một lệnh ghi đơn.

### 2.10.2 Cấu hình trường nhiều bit (`Bit Field`): Công thức tổng quát với `MODER`

Các thanh ghi như `MODER`, `PUPDR`, `OSPEEDR` dùng **2 bit** cho mỗi chân `Pin` (`0..15`), với `Mode` chỉ nhận giá trị từ `0` đến `3` (`00`: Input, `01`: Output, `10`: Alternate Function, `11`: Analog):

$$\text{Position} = 2 \times \text{Pin}, \qquad \text{Mask} = 3\text{U} \ll \text{Position}$$

$$\text{NewValue} = (\text{OldValue} \ \& \ \sim\text{Mask}) \ | \ (\text{Mode} \ll \text{Position})$$

Áp dụng cho **`PA6`** ($\text{Pin} = 6 \Rightarrow \text{Position} = 12$, `Mode = 1` Output, **Hình 2.10**): xóa sạch bit `[13:12]` trước rồi mới nạp `01b` để không dính bit cũ còn sót lại:

```c
GPIOA->MODER &= ~(3U << (6U * 2U));   /* Xóa sạch bit [13:12] về 00, giữ nguyên 30 bit khác */
GPIOA->MODER |=  (1U << (6U * 2U));   /* Ghi mã 01 (Output) vào bit [13:12] */
```

<div align="center">

![Minh họa 4 bước xóa và nạp trường 2-bit MODER[13:12] của chân PA6 trên thanh ghi 32-bit](images/ch03/fig_03_10_bit_field_moder_pa6.png)

*Hình 2.10 – Quá trình xóa và cập nhật trường 2-bit `MODER[13:12]` của chân `PA6` trên thanh ghi 32-bit `GPIOA->MODER` mà vẫn bảo toàn nguyên vẹn 30 bit còn lại (gồm vùng SWD `PA13/PA14`).*

</div>

---

## 2.11 Tổ chức chương trình nhiều mô-đun (`.h` và `.c`)

Một dự án C nhúng chuẩn tách giao diện (`.h`) khỏi phần cài đặt (`.c`) (**Hình 2.11**) và tuân thủ các quy tắc:
1. **Phân biệt khai báo (*Declaration*) và định nghĩa (*Definition*) biến:**
   - **Định nghĩa biến** (`uint32_t g_counter = 0U;`) cấp phát bộ nhớ RAM và **chỉ được xuất hiện một lần duy nhất** trong toàn chương trình (đặt trong một tệp `.c`).
   - **Khai báo `extern`** (`extern uint32_t g_counter;`) chỉ thông báo kiểu và tên biến cho trình biên dịch, có thể xuất hiện ở nhiều đơn vị biên dịch (thường đặt trong tệp `.h`).
   - **Tránh lỗi `multiple definition`:** Không đặt định nghĩa biến toàn cục thông thường (`uint32_t g_counter = 0U;`) trong tệp `.h` nếu tệp `.h` đó được `#include` vào nhiều tệp `.c` (ví dụ cả `main.c` và `led.c` cùng `#include "app.h"` → Linker sẽ báo lỗi *multiple definition of `g_counter`*).
2. **Header Guard (`#ifndef / #define / #endif`):** Ngăn nội dung cùng một tệp `.h` bị chèn lặp lại nhiều lần trong **cùng một đơn vị biên dịch**.
3. **Quy ước đặt tên thống nhất toàn giáo trình:** `g_` cho biến toàn cục, `s_` cho biến `static` nội bộ tệp `.c`, `p` cho con trỏ (ví dụ `pGPIOA_ODR`). Khuyến nghị ưu tiên giữ biến nội bộ là `static` trong tệp `.c` và cung cấp hàm truy xuất thay vì dùng `extern` tràn lan.

<div align="center">

![Sơ đồ tổ chức dự án đa mô-đun gồm main.c, led.c/h, button.c/h qua quá trình Compile và Link](images/ch02/fig_2_11_modular_compile_link.png)

*Hình 2.11 – Sơ đồ tổ chức dự án nhúng đa mô-đun (`main.c`, `led.h/.c`, `button.h/.c`), cơ chế tiền xử lý `#include` và quy trình biên dịch – liên kết.*

</div>

---

## 2.12 Ví dụ tổng hợp Bare-metal trên STM32F407 (Minh họa ngôn ngữ C)

> [!IMPORTANT] **Phân định phạm vi giữa Chương 02 và Chương 03 (GPIO):**
> **Chương 02 dạy cách viết và hiểu câu lệnh C** (thao tác bit, đọc/ghi thanh ghi, tổ chức mô-đun `.h`/`.c`); **Chương 03 mới dạy đầy đủ nguyên lý phần cứng GPIO và cấu hình chuẩn**. Các ví dụ dưới đây chỉ minh họa cách dùng C thao tác trên thanh ghi phần cứng của **Kit F4VE** (`LED1 = PA6`, `LED2 = PA7` Active-Low; `WK_UP = PA0` Active-High).

### 2.12.1 Cấp độ 1 – Điều khiển LED `PA6` bằng thao tác bit

```c
#include "stm32f4xx.h"

int main(void) {
    RCC->AHB1ENR |= (1UL << 0);                     /* Bật clock GPIOA */
    (void)RCC->AHB1ENR;

    GPIOA->BSRR   =  (1UL << 6);                    /* Đặt mức HIGH (tắt LED1) trước */
    GPIOA->MODER  &= ~(3UL << (6U * 2U));           /* Xóa trường 2-bit PA6 */
    GPIOA->MODER  |=  (1UL << (6U * 2U));           /* Ghi mã 01 (Output) */
    GPIOA->OTYPER &= ~(1UL << 6);                   /* Push-Pull */

    GPIOA->BSRR = (1UL << (6U + 16U));              /* Kéo LOW -> bật LED1 */
    while (1) { }
}
```

### 2.12.2 Cấp độ 2 – Kiểm tra bit từ thanh ghi `IDR` (`PA0`)

Đoạn mã minh họa phép AND kiểm tra bit `(GPIOA->IDR & (1UL << 0)) != 0UL`. Vì biến `btn_pressed` chỉ được cập nhật và sử dụng bên trong `main()`, **không cần khai báo `volatile`** *(không nên lạm dụng `volatile` như giải pháp mặc định chỉ để quan sát biến trên Debugger)*:

```c
#include <stdbool.h>
#include "stm32f4xx.h"

int main(void) {
    bool btn_pressed = false;
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));

    while (1) {
        btn_pressed = ((GPIOA->IDR & (1UL << 0)) != 0UL);
        (void)btn_pressed;
    }
}
```

### 2.12.3 Cấp độ 3 – Điều kiện và luồng điều khiển C (`PA0 → PA6`)

Sau khi đã cấu hình `PA0` (Input Pull-down) và `PA6` (Output Push-Pull) như hai cấp độ trên, vòng lặp chính dùng cấu trúc `if / else` đọc bit `IDR[0]` để ghi `BSRR`:

```c
    while (1) {
        if ((GPIOA->IDR & (1UL << 0)) != 0UL) {
            GPIOA->BSRR = (1UL << (6U + 16U));      /* Nhấn WK_UP -> Bật sáng LED1 */
        } else {
            GPIOA->BSRR = (1UL << 6);               /* Nhả WK_UP  -> Tắt LED1 */
        }
    }
```

| Trạng thái nút `WK_UP` (`PA0`) | Bit `GPIOA->IDR[0]` | Lệnh ghi `GPIOA->BSRR` | Bit `GPIOA->ODR[6]` | Trạng thái LED1 (`D1`, Active-Low) |
|:---:|:---:|:---:|:---:|:---:|
| Không nhấn | `0` | `1UL << 6` (`PA6 = 3,3 V`) | `1` | **Tắt** |
| Đang nhấn | `1` | `1UL << 22` (`PA6 = 0 V`) | `0` | **Sáng** |

*Bảng 2.10 – Đối chiếu mức logic thanh ghi với trạng thái vật lý LED Active-Low.*

### 2.12.4 Cấp độ 4 – Tách chương trình thành các mô-đun `.h` / `.c`

*(Lưu ý cấu trúc: Hai hàm `LED_Init()` và `Button_Init()` dưới đây cùng bật clock `GPIOA` để minh họa hai mô-đun độc lập; trong dự án thực tế có thể gom chung thao tác bật clock vào một hàm `Board_Clock_Init()` dùng chung.)*

```c
/* ==================== FILE: led.h ==================== */
#ifndef LED_H
#define LED_H

void LED_Init(void);
void LED1_On(void);
void LED1_Off(void);
void LED2_Toggle(void);

#endif /* LED_H */
```

```c
/* ==================== FILE: led.c ==================== */
#include "led.h"
#include "stm32f4xx.h"

#define LED1_PIN  6U
#define LED2_PIN  7U

void LED_Init(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    GPIOA->BSRR    = (1UL << LED1_PIN) | (1UL << LED2_PIN);
    GPIOA->MODER  &= ~((3UL << (LED1_PIN * 2U)) | (3UL << (LED2_PIN * 2U)));
    GPIOA->MODER  |=  ((1UL << (LED1_PIN * 2U)) | (1UL << (LED2_PIN * 2U)));
    GPIOA->OTYPER &= ~((1UL << LED1_PIN) | (1UL << LED2_PIN));
}

void LED1_On(void)     { GPIOA->BSRR = (1UL << (LED1_PIN + 16U)); }
void LED1_Off(void)    { GPIOA->BSRR = (1UL << LED1_PIN); }
/* Lưu ý: ^= trên ODR là thao tác Read-Modify-Write, chỉ minh họa trong ứng dụng đơn giản */
void LED2_Toggle(void) { GPIOA->ODR ^= (1UL << LED2_PIN); }
```

```c
/* ==================== FILE: button.h ==================== */
#ifndef BUTTON_H
#define BUTTON_H

#include <stdbool.h>

void Button_Init(void);
bool Button_WKUP_IsPressed(void);

#endif /* BUTTON_H */
```

```c
/* ==================== FILE: button.c ==================== */
#include "button.h"
#include "stm32f4xx.h"

void Button_Init(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));
}

bool Button_WKUP_IsPressed(void) {
    return ((GPIOA->IDR & (1UL << 0)) != 0UL);
}
```

```c
/* ==================== FILE: main.c ==================== */
#include "led.h"
#include "button.h"

int main(void) {
    LED_Init();
    Button_Init();

    while (1) {
        if (Button_WKUP_IsPressed()) {
            LED1_On();
        } else {
            LED1_Off();
        }
    }
}
```

---

## 2.13 Tổng kết và câu hỏi ôn tập

### 2.13.1 Tiêu chí năng lực hoàn thành Chương 02

| Năng lực | Yêu cầu đầu ra cần chứng minh |
|:---|:---|
| **Dự đoán tác động C** | **Phân tích biểu thức C và dự đoán kết quả thao tác trên thanh ghi trước khi chạy chương trình.** |
| **C cơ bản & Bit** | Đọc/viết hàm, `enum`, phép dịch bit không dấu (`3U << 12U`), cập nhật trường nhiều bit an toàn. |
| **Kiểu dữ liệu** | Chọn đúng `<stdint.h>`, `<stdbool.h>` và giải thích lưu trữ Little-Endian (không nhầm thứ tự bit). |
| **Bộ nhớ** | Phân biệt `Scope`, `Linkage`, `Storage duration` và vai trò `.text`, `.rodata`, `.data`, `.bss`, Heap, Stack. |
| **Con trỏ** | Phân biệt `ptr`, `&ptr`, `*ptr`, truyền địa chỉ vào hàm và kết hợp `const`/`volatile`. |
| **`volatile` & `const`** | Giải thích giới hạn không atomic của `volatile`, đối chiếu `-O0`/`-O2` trên Disassembly. |
| **Địa chỉ & `struct`** | Tính `Peripheral Base + Register Offset`, kiểm chứng `struct` bằng `sizeof`, `offsetof`, `_Static_assert`. |
| **Debugger & Mô-đun** | Quan sát *Memory*, *Watch*, *SFRs* và tách dự án `.h`/`.c` đúng Header Guard và `extern`. |

*Bảng 2.11 – Tiêu chí đánh giá năng lực hoàn thành Chương 02 trước khi bước sang Chương 03 (GPIO).*

### 2.13.2 Câu hỏi ôn tập

1. Phân biệt **Bare-metal**, lập trình mức thanh ghi, **CMSIS-Core**, **CMSIS-Device** và **HAL**.
2. Cho `uint32_t value = 0x12345678U;` tại địa chỉ minh họa `0x2000 0010` trên Cortex-M4 Little-Endian. Liệt kê giá trị từng byte từ `0x2000 0010` đến `0x2000 0013`; thứ tự bit trong byte `0x78` có bị đảo không?
3. Phân biệt `Scope`, `Linkage` và `Storage duration` của: `uint32_t a;`, `static uint32_t b;` (ngoài hàm) và `static uint32_t c;` (trong hàm).
4. **Vì sao `volatile` không bảo đảm tính nguyên tử của `counter++`?**
5. **Vì sao không thể áp dụng cùng một kiểu thao tác `|=`, `&= ~` cho tất cả các thanh ghi ngoại vi?** (Liên hệ `EXTI->PR` W1C và `GPIOA->BSRR`).
6. Giải mã từng thành phần của biểu thức `GPIOA->MODER &= ~(3U << (6U * 2U));` và tác động của nó lên phần cứng.
7. Phân biệt *Compiler padding* với trường `Reserved` trong `MY_RCC_TypeDef`; vì sao không được đọc/ghi tùy ý vùng `Reserved`?
8. Giải thích lỗi `multiple definition` khi đặt định nghĩa biến toàn cục trong tệp `.h` và phân biệt `extern uint32_t g_x;` với `uint32_t g_x = 0U;`.

---

## 2.14 Bài tập vận dụng và thực hành Debugger (`C3-01` đến `C3-24`)

Để phù hợp thời lượng **2 buổi (`Buổi 02` – `Lab2a` & `Buổi 03` – `Lab2b`)**, 24 bài tập giữ nguyên mã liên kết `C3-01`–`C3-24` nhưng phân loại rõ theo hai buổi học, phần tự học và phần đánh giá:

| Nhóm bài | Mã bài | Phân loại triển khai (`Buổi 02` & `Buổi 03`) |
| :--- | :---: | :--- |
| **Cơ bản C** | `C3-01` – `C3-05` | **Buổi 02 (`Lab2a`):** Chọn `C3-01`, `C3-05` làm tại lớp; `C3-02`, `C3-03`, `C3-04` tự học. |
| **Bộ nhớ & Con trỏ** | `C3-06` – `C3-10` | **Buổi 02 (`Lab2a`):** Trọng tâm tại lớp `C3-07`, `C3-10`; `C3-06`, `C3-08`, `C3-09` tự học. |
| **`volatile` & Tối ưu** | `C3-11` – `C3-14` | **Buổi 02 (`Lab2a`):** Bắt buộc thực hiện thí nghiệm `C3-11`; `C3-12`, `C3-13`, `C3-14` tự học/củng cố. |
| **Bit & Trường bit** | `C3-15` – `C3-19` | **Buổi 03 (`Lab2b`):** Trọng tâm tại lớp `C3-17`, `C3-19`; `C3-15`, `C3-16`, `C3-18` tự học. |
| **Phần cứng & Mô-đun** | `C3-20` – `C3-24` | **Buổi 03 (`Lab2b`):** Thực hành chính `C3-20` (`GPIOA` CMSIS-Device); tự luyện mô-đun `.h/.c` chuẩn bị trước Buổi 04 (`Lab3a`): `C3-21`–`C3-23`; đánh giá: `C3-24`. |

### Nhóm 1 – Bài tập C cơ bản (`C3-01` đến `C3-05`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-01** | Chuyển đổi hệ cơ số | Biểu diễn `12`, `45`, `168`, `4095` sang dạng nhị phân và thập lục phân (Hex). |
| **C3-02** | Kiểu dữ liệu & kích thước | Dùng `sizeof()` kiểm tra kích thước `bool`, `uint8_t`, `int16_t`, `uint32_t`, `uint64_t`, `uint32_t *` trên STM32F407. |
| **C3-03** | Rẽ nhánh điều kiện | Dùng `enum` trạng thái và `switch-case` trả về mã xử lý tương ứng. |
| **C3-04** | Vòng lặp & mảng | Duyệt mảng 8 phần tử `uint16_t` bằng `for`, tìm giá trị lớn nhất và trung bình cộng. |
| **C3-05** | Hàm thao tác bit | Viết 3 hàm `SetBit`, `ClearBit`, `CheckBit`; thử với `0x0000 00A5U` và giải thích bằng nhị phân. |

### Nhóm 2 – Bài tập biểu diễn bộ nhớ và con trỏ (`C3-06` đến `C3-10`)

| Mã | Chủ đề | Yêu cầu thực hiện & Minh chứng Debugger |
|:-:|:---|:---|
| **C3-06** | Địa chỉ biến & Little-Endian | Khai báo `volatile uint32_t val = 0x12345678U;` và `uintptr_t addr = (uintptr_t)&val;`; **phân biệt rõ giá trị của `val`, địa chỉ `&val` và giá trị địa chỉ lưu trong `addr`**. |
| **C3-07** | Đọc/ghi qua con trỏ | Khai báo `uint32_t x = 10U; uint32_t *ptr = &x;`, đổi `x` thành `55U` qua `*ptr`. |
| **C3-08** | Chuyển hướng con trỏ | Tạo `y = 20U;`, chuyển `ptr = &y;` rồi ghi `*ptr = 99U;`; kiểm chứng `x` không đổi. |
| **C3-09** | Truyền địa chỉ vào hàm | Viết `void Swap_U32(uint32_t *a, uint32_t *b)` và đối chiếu với bản truyền tham trị. |
| **C3-10** | Quan sát Memory & Watch | Mở cửa sổ *Memory* và *Watch/Expressions* cho `C3-06..C3-09`; **nộp ảnh chụp thể hiện rõ địa chỉ và dữ liệu thực tế trong bộ nhớ**, chú thích 4 byte Little-Endian, giá trị `ptr` và `&ptr`. |

### Nhóm 3 – Bài tập `volatile` và tối ưu hóa (`C3-11` đến `C3-14`)

| Mã | Chủ đề | Yêu cầu thực hiện & Phân tích |
|:-:|:---|:---|
| **C3-11** | So sánh `-O0` và `-O2` | Biên dịch `Wait_Normal()` và `Wait_Volatile()` (Mục 2.6.2) ở `-O0` và `-O2`. |
| **C3-12** | Quan sát Disassembly | Mở *Disassembly*, đối chiếu số lần đọc biến và xem lệnh đọc có nằm trong vòng lặp không *(không yêu cầu cố định một lệnh Assembly cụ thể vì phụ thuộc trình biên dịch)*. |
| **C3-13** | Biến chia sẻ ISR | Giải thích vì sao chương trình chạy đúng ở `-O0` nhưng treo khi chuyển sang `-O2` nếu quên `volatile`. |
| **C3-14** | Giới hạn tính nguyên tử | Phân tích chuỗi lệnh đọc–cộng–ghi của `g_vol_counter++;` để chứng minh `volatile` không bảo đảm tính nguyên tử. |

### Nhóm 4 – Bài tập thanh ghi giả lập và thao tác trường bit (`C3-15` đến `C3-19`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-15** | SET / CLEAR / TOGGLE | Trên `uint32_t sim_reg = 0U;`, bật bit `0`, `6`, `7`, đảo bit `6`, xóa bit `7` và kiểm chứng Hex từng bước. |
| **C3-16** | Mặt nạ trường 2-bit | Viết macro `PIN_MASK_2BIT(pin)` và `PIN_VAL_2BIT(pin, mode)` cho chân `0..15`. |
| **C3-17** | Cập nhật trường bit an toàn | Cho `sim_moder = 0xA800 2004U;` (`PA13/14 = 10b` SWD, `PA6 = 10b`, `PA1 = 01b`). Cập nhật `PA6` và `PA7` sang `01b` (`0xA800 5004U`); chứng minh `PA1` và vùng SWD (`0xA800...`) được bảo toàn nguyên vẹn. |
| **C3-18** | Tra RM0090 tính địa chỉ | Từ Bảng 2.8 và RM0090: (a) Tìm địa chỉ `GPIOA_MODER`, `IDR`, `ODR`, `BSRR`; (b) `GPIOD_ODR` (`0x4002 0C14`); (c) Từ `0x4002 3830` và `RCC_BASE = 0x4002 3800`, tìm Offset và tên thanh ghi. |
| **C3-19** | Ánh xạ `struct` & `offsetof` | Khai báo `MY_GPIO_TypeDef` và `MY_RCC_TypeDef`, viết `_Static_assert(offsetof(...))` cho `MODER`, `IDR`, `ODR`, `BSRR`, `AFR`, `AHB1ENR` và biên dịch kiểm chứng. |

### Nhóm 5 – Bài tập phần cứng STM32F407 và Debugger (`C3-20` đến `C3-24`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-20** | Truy cập địa chỉ thanh ghi | Dùng các địa chỉ đã xác minh sẵn (`RCC_AHB1ENR = 0x4002 3830`, `GPIOA_MODER = 0x4002 0000`, `GPIOA_BSRR = 0x4002 0018`), giải thích nguồn gốc địa chỉ theo RM0090 và viết mã bật/tắt LED1 `PA6` *(không tự thử nghiệm đọc/ghi trên vùng địa chỉ tùy ý)*. |
| **C3-21** | Xây dựng mô-đun LED | Tổ chức cặp tệp `led.h` / `led.c` điều khiển `D1 (PA6)` và `D3 (PA7)` (Active-Low, tắt sẵn tránh lóe). |
| **C3-22** | Xây dựng mô-đun Button | Tổ chức cặp tệp `button.h` / `button.c` đọc `WK_UP (PA0)` (Active-High, Pull-down) trả về `bool`. |
| **C3-23** | Tích hợp LED & Button | Ghép trong `main.c`: giữ `WK_UP` bật sáng `D1` tắt `D3`; nhả `WK_UP` bật sáng `D3` tắt `D1`. |
| **C3-24** | Kiểm chứng Debugger | Đặt Breakpoint trong `main()`, mở *SFRs / System Viewer*, **ghi lại giá trị `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->IDR`, `GPIOA->ODR` trước và sau từng thao tác và giải thích vì sao giá trị thay đổi**. |

---

## 2.15 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024)*: Chapter 2 (*Memory and bus architecture*), Chapter 7 (*RCC*), Chapter 8 (*GPIO – Table 40*).
2. STMicroelectronics, *PM0214 Programming Manual*, Section 2.2 (*Memory model – Little-endian format*).
3. Arm Limited, *Cortex Microcontroller Software Interface Standard (CMSIS)* — CMSIS-Core & CMSIS-Device Documentation.
4. ISO/IEC, *ISO/IEC 9899:1999 / ISO/IEC 9899:2011 (C99 / C11 Standard)* — `<stdint.h>`, `<stdbool.h>`, `volatile`, `offsetof`, `_Static_assert`.
5. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 4 (*Memory mapping*).

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407](Chương%2001%20(Mới)%20-%20Kiến%20trúc%20hệ%20thống,%20cơ%20chế%20khởi%20động%20và%20quản%20lý%20hoạt%20động%20của%20STM32F407.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 03: Cổng vào ra đa năng GPIO và Điều khiển cơ bản →](Chương%2003%20(Mới)%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_02 #bare_metal #stdint #stdbool #little_endian #volatile #const #con_tro #struct_mapping #offsetof #cmsis #bit_field #header_guard #debugger #kit_f4ve #rm0090
