> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 02 - Quản lý xung nhịp hệ thống Clock Tree và Khởi động|← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 04 - Cổng vào ra đa năng GPIO và Điều khiển cơ bản|Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →]]

---

# Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal (Thanh ghi)

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này xây dựng nền tảng ngôn ngữ C, tổ chức bộ nhớ và phương pháp truy cập thanh ghi trên STM32F407 theo tuyến kiến thức tích lũy từ cơ bản đến điều khiển phần cứng: bản chất lập trình Bare-metal và phân biệt với CMSIS-Device/HAL; hệ thống hóa cú pháp C cơ bản phục vụ lập trình nhúng; kiểu dữ liệu kích thước cố định (`<stdint.h>`, `<stdbool.h>`) và bố trí Little-Endian trên Cortex-M4; phạm vi (`Scope`), thời gian tồn tại (`Storage duration`) và mô hình phân vùng bộ nhớ (Flash, SRAM, Peripheral); nguyên lý con trỏ và truyền địa chỉ vào hàm; bản chất từ khóa `volatile`, `const` và kiểm chứng trên cửa sổ Disassembly; truy cập thanh ghi qua địa chỉ tuyệt đối, ánh xạ cấu trúc `struct` kèm kiểm chứng `offsetof`/`_Static_assert`; tính địa chỉ từ Base Address và Offset; phép toán bit và cập nhật trường nhiều bit (`Bit Field`); tổ chức dự án đa mô-đun `.h`/`.c`; ví dụ điều khiển nút nhấn `PA0` và LED `PA6` chia theo 4 cấp độ cùng hệ thống 24 bài tập phân tầng (`C3-01` đến `C3-24`) gắn với Debugger.

> [!NOTE] **Mục tiêu học tập**
> Sau khi hoàn thành chương này, người học có khả năng:
> 1. Phân biệt rõ các khái niệm **Bare-metal**, lập trình mức thanh ghi (*Register-level*), **CMSIS-Core**, **CMSIS-Device** và thư viện **HAL**; giải thích sự khác nhau giữa kiến trúc I/O của 8051 và không gian địa chỉ phẳng của STM32F407.
> 2. Vận dụng các thành phần cơ bản của ngôn ngữ C (biến, hằng, toán tử, điều kiện, vòng lặp, hàm, mảng), thư viện `<stdint.h>`, `<stdbool.h>` và giải thích cách lưu trữ số nguyên 32-bit theo chuẩn Little-Endian trên Cortex-M4.
> 3. Phân biệt phạm vi truy cập (`Scope`) và thời gian tồn tại (`Storage duration`) của biến toàn cục, cục bộ, `static`, `const` gắn với các vùng nhớ `.text`, `.rodata`, `.data`, `.bss`, Heap và Stack.
> 4. Sử dụng con trỏ để đọc/ghi dữ liệu, chuyển hướng con trỏ và truyền địa chỉ vào hàm; phân biệt được các dạng kết hợp `const`, `volatile` với con trỏ.
> 5. Giải thích đúng bản chất từ khóa `volatile` đối với trình biên dịch, kiểm chứng bằng cửa sổ Disassembly ở các mức tối ưu `-O0`/`-O2`, và nêu rõ giới hạn của `volatile` về tính nguyên tử.
> 6. Tính địa chỉ thanh ghi từ bảng *Register Map* của RM0090, xây dựng và kiểm chứng cấu trúc ánh xạ thanh ghi bằng `sizeof`, `offsetof`, `_Static_assert`.
> 7. Thực hiện chính xác các phép toán bit (`SET`, `CLEAR`, `TOGGLE`, `CHECK`) và cập nhật trường nhiều bit (như `GPIOA->MODER &= ~(3U << (6U * 2U));`).
> 8. Tổ chức chương trình thành các mô-đun `.h`/`.c` đúng quy chuẩn Header Guard, `extern`, và dùng Debugger quan sát biến, bộ nhớ, thanh ghi.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc lõi Cortex-M4, Bus Matrix (AHB1/APB1/APB2) và bản đồ bộ nhớ 4 GB.
> - Chương 2: Quản lý xung nhịp RCC và nguyên tắc cấp xung qua cơ chế Clock Gating trước khi truy cập ngoại vi.

---

> [!NOTE] **Kiến thức tiên quyết và liên kết chương (Buổi 02–03):**
> - **Kế thừa từ Chương 01 & 02:** Bản đồ bộ nhớ 4 GB (`Flash`, `SRAM`, `Peripheral Region`), khái niệm `Memory-Mapped I/O`, địa chỉ cơ sở ngoại vi (`GPIOA_BASE`, `RCC_BASE`) và nhu cầu bật Clock Gating trước khi truy cập thanh ghi.
> - **Lộ trình tích lũy 2 buổi:** Buổi 02 củng cố C nhúng, kiểu `<stdint.h>`, phân vùng bộ nhớ, **con trỏ trên biến thường** và `volatile`; Buổi 03 nối sang con trỏ địa chỉ tuyệt đối, `Base + Offset`, ánh xạ `struct` CMSIS-Device, thao tác bit/trường bit và tổ chức mô-đun `.h/.c`.
> - **Chuẩn bị cho chương sau:** Mọi biểu thức cấu hình thanh ghi ở Chương 04–10 (như `GPIOA->MODER &= ~(3U << 12);`) đều xuất phát trực tiếp từ chương này.

## 3.1 Tổng quan lập trình C trong hệ thống nhúng và Bare-metal

### 3.1.1 Khái niệm Bare-metal, CMSIS và HAL

Trong lập trình hệ thống nhúng, cần phân biệt rạch ròi bốn thuật ngữ thường hay bị đánh đồng:
- **Bare-metal:** Chương trình chạy trực tiếp trên phần cứng vi điều khiển mà **không có hệ điều hành (OS)** quản lý ứng dụng. Bare-metal **không** đồng nghĩa với việc cấm dùng mọi thư viện hỗ trợ.
- **Lập trình mức thanh ghi (*Register-level programming*):** Phương pháp cấu hình và điều khiển ngoại vi bằng cách đọc/ghi trực tiếp vào các thanh ghi chức năng của chip.
- **CMSIS-Core và CMSIS-Device:** Chuẩn do ARM và STMicroelectronics cung cấp. **CMSIS-Core** (`core_cm4.h`) định nghĩa thanh ghi lõi Cortex-M4 (`SysTick`, `NVIC`, `SCB`); **CMSIS-Device** (`stm32f407xx.h`) định nghĩa sẵn địa chỉ cơ sở, cấu trúc `struct` và mặt nạ bit của từng thanh ghi ngoại vi. Khi dùng CMSIS-Device, người học vẫn đang lập trình trực tiếp trên thanh ghi.
- **HAL (*Hardware Abstraction Layer*):** Lớp thư viện trừu tượng hóa mức cao hơn (`stm32f4xx_hal.h`), đóng gói chuỗi thao tác thanh ghi thành các hàm API và cấu trúc khởi tạo thuận tiện cho phát triển ứng dụng lớn.

<div align="center">

![So sánh kiến trúc chương trình có hệ điều hành và kiến trúc Bare-metal](../images/ch03/fig_03_1_baremetal_vs_os.png)

*Hình 3.1 – So sánh khái quát kiến trúc chương trình có hệ điều hành (OS/Driver) và kiến trúc Bare-metal trên STM32F407.*

</div>

So với chương trình chạy qua nhiều lớp trừu tượng, lập trình mức thanh ghi trên nền Bare-metal giúp kiểm soát rõ ràng từng thao tác phần cứng, giảm độ phức tạp của các lớp gọi hàm trung gian và thuận tiện đối chiếu trực tiếp với tài liệu RM0090. Tuy nhiên, cần lưu ý rằng lập trình trực tiếp **không mặc nhiên bảo đảm** thời gian đáp ứng cố định ở mức 1 chu kỳ máy hay luôn nhanh hơn HAL trong mọi tình huống: một câu lệnh C có thể dịch thành nhiều lệnh máy, còn thời gian thực thi thực tế phụ thuộc vào tốc độ bus, số chu kỳ chờ của bộ nhớ Flash (*Wait States*), cơ chế phân xử Bus Matrix và đặc tính ngoại vi.

### 3.1.2 Khác biệt giữa vi điều khiển 8-bit (8051) và 32-bit (STM32F407)

Khi chuyển từ dòng vi điều khiển 8-bit (như 8051) sang STM32F407, sự khác biệt nằm ở chính kiến trúc phần cứng:

| Tiêu chí so sánh | Vi điều khiển 8-bit (8051) | Vi điều khiển 32-bit ARM Cortex-M4 (STM32F407) |
|:---|:---|:---|
| **Không gian địa chỉ** | Tách biệt giữa RAM nội, ROM và vùng thanh ghi SFR (`0x80`–`0xFF`). | **Không gian địa chỉ phẳng 4 GB (Memory-Mapped I/O):** Bộ nhớ và toàn bộ thanh ghi ngoại vi dùng chung một không gian địa chỉ 32-bit. |
| **Cách quản lý Port I/O** | Một thanh ghi 8-bit đại diện trực tiếp cho Port (ví dụ `P0 = 0xFF;`). | Mỗi cổng GPIO gồm **10 thanh ghi 32-bit** (`MODER`, `OTYPER`, `IDR`, `ODR`, `BSRR`...) truy cập qua con trỏ cấu trúc (`GPIOA->ODR`). |
| **Kiến trúc truy cập Bus** | Kiến trúc bus nội đơn giản theo mô hình 8051 cổ điển, ít tầng phân chia ngoại vi. | **Ma trận Bus đa tầng (Bus Matrix)** tách các nhánh tốc độ khác nhau AHB1, APB1, APB2. |
| **Cấp xung ngoại vi** | Ngoại vi sẵn sàng hoạt động ngay khi cấp nguồn. | **Cơ chế Clock Gating:** Sau Reset, hầu hết ngoại vi bị tắt xung nhịp; bắt buộc bật bit tương ứng trong `RCC` trước khi ghi thanh ghi. |

*Bảng 3.1 – Đối chiếu đặc điểm kiến trúc truy cập phần cứng giữa mô hình 8051 cổ điển và STM32F407 (không khái quát cho mọi biến thể 8051 mở rộng).*

---

## 3.2 Cơ sở ngôn ngữ C phục vụ lập trình nhúng

Mục này hệ thống hóa nhanh các thành phần cốt lõi của ngôn ngữ C được sử dụng xuyên suốt các chương điều khiển ngoại vi, giúp người học kết nối trực tiếp cú pháp C với thao tác phần cứng.

### 3.2.1 Cấu trúc chương trình C, biến, hằng và tiền xử lý

Một chương trình C nhúng tối thiểu gồm các chỉ thị tiền xử lý (`#include`, `#define`), khai báo hằng/biến, nguyên mẫu hàm và hàm điểm vào `main()`:

```c
#include <stdint.h>                 /* Nạp định nghĩa kiểu nguyên kích thước cố định */
#include <stdbool.h>                /* Nạp kiểu logic bool, true, false */

#define LED1_PIN       6U           /* Thay thế văn bản ở giai đoạn tiền xử lý, không có kiểu riêng */
const uint32_t MAX_BLINK = 10U;     /* Biến hằng chỉ đọc, có kiểm tra kiểu (vị trí lưu tùy scope/linker) */

uint32_t Sum_Two(uint32_t a, uint32_t b);  /* Nguyên mẫu hàm (Function Prototype) */

int main(void) {
    uint32_t count = Sum_Two(2U, 3U);
    while (1) {                     /* Vòng lặp vô hạn giữ chương trình nhúng chạy liên tục */
        (void)count;
    }
}

uint32_t Sum_Two(uint32_t a, uint32_t b) {
    return a + b;
}
```

### 3.2.2 Các nhóm toán tử và thứ tự ưu tiên thường dùng

Để đọc và viết đúng biểu thức cấu hình thanh ghi, cần phân biệt rành mạch giữa **toán tử logic** (`&&`, `||`, `!` — cho kết quả đúng/sai) và **toán tử thao tác từng bit** (`&`, `|`, `^`, `~` — tác động lên từng bit nhị phân):

| Nhóm toán tử | Ký hiệu | Ý nghĩa & Ứng dụng trong lập trình thanh ghi |
|:---|:---:|:---|
| **Số học** | `+`, `-`, `*`, `/`, `%` | Tính vị trí bit (`pin * 2U`), tính hệ số chia `PSC`/`ARR`. |
| **So sánh** | `==`, `!=`, `>`, `<`, `>=`, `<=` | Kiểm tra cờ trạng thái hoặc ngưỡng đo cảm biến. |
| **Logic** | `&&`, `\|\|`, `!` | Ghép điều kiện rẽ nhánh (`if (btn_ok && led_en)`). |
| **Thao tác bit** | `&`, `\|`, `^`, `~` | Lọc bit (`&`), đặt bit (`\|`), đảo bit (`^`), đảo mặt nạ (`~`). |
| **Dịch bit** | `<<`, `>>` | Dịch bit `1U` hoặc mặt nạ đến đúng vị trí trường bit (`3U << 12`). |
| **Gán kết hợp** | `+=`, `-=`, `\|=`, `&=`, `^=` | Cập nhật giá trị biến hoặc thanh ghi ngắn gọn (`reg \|= mask;`). |

*Bảng 3.2 – Các nhóm toán tử cốt lõi trong ngôn ngữ C nhúng.*

> [!WARNING] **Hai lỗi rất phổ biến với toán tử trong C nhúng:**
> - **Nhầm phép gán `=` với phép so sánh `==`:** Câu lệnh `if (button = 1U)` thực hiện **gán** `1U` vào `button` và luôn đánh giá là đúng (khác `0`), thay vì so sánh `if (button == 1U)`.
> - **Nhầm `&&` với `&`, hoặc quên ngoặc khi so sánh bit:** `if (a && b)` là AND logic (đúng/sai), còn `reg = a & b;` là AND từng bit. Vì `!=` và `==` có độ ưu tiên cao hơn `&`, bắt buộc viết `if ((reg & mask) != 0U)`.

### 3.2.3 Cấu trúc điều khiển, vòng lặp, hàm và mảng

Các cấu trúc điều khiển (`if / else`, `switch`), vòng lặp (`for`, `while`, `do-while`), hàm và mảng được dùng trực tiếp để kiểm tra nút nhấn, tạo mẫu LED và quản lý danh sách chân:

```c
/* Ví dụ kết hợp mảng, vòng lặp, điều kiện và hàm trong điều khiển LED giả lập */
static uint8_t g_led_pattern[4] = {0U, 1U, 1U, 0U};

bool Is_Led_Active(uint8_t index) {
    if (index >= 4U) {
        return false;
    }
    return (g_led_pattern[index] != 0U);
}

uint32_t Count_Active_Leds(void) {
    uint32_t total = 0U;
    for (uint8_t i = 0U; i < 4U; i++) {
        if (Is_Led_Active(i)) {
            total++;
        }
    }
    return total;
}
```

---

## 3.3 Kiểu dữ liệu và biểu diễn dữ liệu

### 3.3.1 Kiểu số nguyên kích thước cố định (`<stdint.h>`) và kiểu logic (`<stdbool.h>`)

Trong chuẩn C truyền thống, độ rộng của `int`, `short`, `long` phụ thuộc vào kiến trúc và ABI của trình biên dịch (với toolchain ARM EABI thông dụng cho STM32F407, `int` thường rộng 32 bit, nhưng không phải quy tắc chung cho mọi nền tảng). Khi làm việc với thanh ghi phần cứng 32-bit, khung truyền UART 8-bit hay bộ đếm Timer 16-bit, việc kiểm soát chính xác số byte là yêu cầu bắt buộc. Thư viện `<stdint.h>` (chuẩn C99), `<stddef.h>` và `<stdbool.h>` cung cấp các kiểu tường minh (`size_t` biểu diễn kích thước đối tượng; `uintptr_t` là kiểu nguyên không dấu tùy chọn của chuẩn C dùng biểu diễn địa chỉ con trỏ khi được triển khai):

| Kiểu dữ liệu chuẩn | Kích thước | Dấu | Miền giá trị | Ứng dụng tiêu biểu trên STM32F407 |
|:---:|:---:|:---:|:---:|:---|
| `bool` (`<stdbool.h>`) | 1 byte | Logic | `false` (`0`), `true` (`1`) | Trạng thái nút nhấn, cờ báo sự kiện đúng/sai. |
| `uint8_t` | 8 bit (1 byte) | Không dấu | $0$ đến $255$ | Bộ đệm byte UART, mã ASCII, chỉ số chân `0..15`. |
| `int8_t` | 8 bit (1 byte) | Có dấu | $-128$ đến $+127$ | Độ lệch nhiệt độ hoặc sai số dải hẹp. |
| `uint16_t` | 16 bit (2 byte) | Không dấu | $0$ đến $65\,535$ | Thanh ghi Timer 16-bit (`PSC`, `ARR`), mặt nạ 16 chân `GPIO_PIN_x`. |
| `int16_t` | 16 bit (2 byte) | Có dấu | $-32\,768$ đến $+32\,767$ | Dữ liệu thô cảm biến quán tính, mã nhiệt độ bù hai DS18B20. |
| `uint32_t` | 32 bit (4 byte) | Không dấu | $0$ đến $4\,294\,967\,295$ | Thanh ghi ngoại vi 32-bit của STM32, địa chỉ bộ nhớ, mốc `uwTick`. |
| `int32_t` | 32 bit (4 byte) | Có dấu | $-2\,147\,483\,648$ đến $+2\,147\,483\,647$ | Tích phân bộ điều khiển PID, kết quả xử lý tín hiệu số. |
| `uint64_t` | 64 bit (8 byte) | Không dấu | $0$ đến $\approx 1{,}84 \times 10^{19}$ | Bộ đếm thời gian dài hoặc mã ROM 64-bit 1-Wire. |

*Bảng 3.3 – Các kiểu dữ liệu chuẩn `<stdint.h>` và `<stdbool.h>` dùng trong lập trình STM32F407.*

> [!TIP] **Quy ước chọn kiểu dữ liệu thực tế:**
> - **Ưu tiên** các kiểu có độ rộng cố định trong `<stdint.h>` cho thanh ghi phần cứng, khung truyền thông và cấu trúc dữ liệu cần kiểm soát chặt kích thước; không nhất thiết biến nào cũng phải dùng `uint32_t` nếu dải giá trị nhỏ. Các kiểu chuẩn như `int`, `unsigned int`, `size_t`, `bool` vẫn có vai trò hợp lý (ví dụ `size_t` cho kích thước mảng, `int` cho hàm `main(void)`).
> - **Phân biệt có dấu và không dấu:** Luôn dùng kiểu **không dấu** (`uint32_t`, hậu tố `U`/`UL`) khi thực hiện phép dịch bit và mặt nạ bit. Dịch trái làm tràn vào bit dấu trên số có dấu (`int32_t`) là hành vi không xác định (*Undefined Behavior*) trong chuẩn C; đồng thời tránh so sánh trực tiếp số có dấu âm với số không dấu.

### 3.3.2 Biểu diễn nhị phân, thập lục phân và thứ tự byte Little-Endian

Mỗi chữ số thập lục phân (Hex) tương ứng đúng **4 bit nhị phân** (1 nibble), nên một giá trị 32-bit gồm đúng 8 chữ số Hex (4 byte). Lõi ARM Cortex-M4 trên STM32F407 mặc định vận hành theo chuẩn **Little-Endian**: **byte có trọng số thấp nhất (LSB) được lưu tại ô nhớ có địa chỉ nhỏ nhất**.

Xét khai báo biến 32-bit sau:

```c
uint32_t value = 0x12345678U;
```

Cách phân tách 4 byte và bố trí của `value` trong bộ nhớ SRAM cùng hiển thị tương ứng trên cửa sổ *Memory* của Debugger được minh họa trên **Hình 3.2**:

<div align="center">

![Biểu diễn biến uint32_t trong bộ nhớ Little-Endian trên Cortex-M4 và cửa sổ Memory Debugger](../images/ch03/fig_03_2_little_endian_uint32.png)

*Hình 3.2 – Biểu diễn biến `uint32_t value = 0x12345678U;` trên 4 byte liên tiếp theo chuẩn Little-Endian của lõi Cortex-M4 và góc nhìn tương ứng trên cửa sổ Memory của Debugger.*

</div>

Từ **Hình 3.2**, người học đối chiếu trực tiếp 4 điểm khi thực hành Debugger:
1. Biến `value` chiếm kích thước **4 byte** (`sizeof(value) == 4`).
2. Giá trị `0x12345678` tách thành 4 byte: `0x12` (MSB), `0x34`, `0x56`, `0x78` (LSB).
3. Trên Cortex-M4 Little-Endian, byte đặt tại địa chỉ thấp nhất (`&value`) là **`0x78`**.
4. Trên cửa sổ *Memory* của Keil MDK hoặc STM32CubeIDE, nếu chọn chế độ xem 8-bit (*Byte*) ta thấy chuỗi `78 56 34 12`, còn khi chọn chế độ xem 32-bit (*Word*) IDE tự ghép lại thành `0x12345678`.

---

## 3.4 Biến và phân vùng bộ nhớ

Khi phân tích biến trong ngôn ngữ C nhúng, cần tách bạch rõ hai thuộc tính độc lập thay vì gộp chung thành "loại vùng nhớ":
- **Phạm vi truy cập (*Scope*):** Vùng mã nguồn được phép nhìn thấy và sử dụng tên biến (trong một khối lệnh `{ }`, trong một tệp `.c`, hay trên toàn dự án).
- **Thời gian tồn tại (*Storage duration*):** Khoảng thời gian ô nhớ của biến tồn tại khi chương trình chạy (chỉ trong lần gọi khối lệnh đó hay tồn tại suốt thời gian hoạt động của MCU).

Từ khóa `static` không phải một vùng nhớ riêng mà là bộ chỉ định làm thay đổi phạm vi liên kết (khi đặt ngoài hàm) hoặc kéo dài thời gian tồn tại sang toàn thời gian chạy (khi đặt trong hàm):

| Cách khai báo biến | Phạm vi truy cập (*Scope*) | Thời gian tồn tại (*Storage duration*) | Vị trí lưu trữ thường gặp |
|:---|:---|:---|:---|
| **Biến toàn cục (`global`)** | Từ vị trí khai báo trở đi; có thể chia sẻ sang tệp khác qua `extern` | Toàn thời gian chạy | SRAM: `.data` (khởi tạo ≠ 0) hoặc `.bss` (= 0) |
| **Biến cục bộ thông thường (`local`)** | Chỉ bên trong hàm hoặc khối `{ }` khai báo | Trong suốt lần thực thi khối đó | Thường trên **Stack** hoặc trực tiếp trong **thanh ghi CPU** (`R0–R3`) |
| **Biến cục bộ `static`** | Chỉ bên trong hàm hoặc khối `{ }` khai báo | Toàn thời gian chạy (giữ giá trị giữa các lần gọi hàm) | SRAM: `.data` hoặc `.bss` |
| **Biến toàn cục `static`** | Giới hạn trong **duy nhất tệp `.c`** chứa nó (không `extern` được) | Toàn thời gian chạy | SRAM: `.data` hoặc `.bss` |
| **Biến hằng `const`** | Tùy vị trí khai báo (toàn cục hoặc cục bộ) | Tùy cách khai báo | Thường đặt trong **Flash (`.rodata`)** nếu là hằng toàn cục/static |

*Bảng 3.4 – Phân biệt phạm vi truy cập, thời gian tồn tại và vị trí lưu trữ thường gặp của các loại biến trong C nhúng.*

> [!NOTE] **Tránh ngộ nhận về biến cục bộ và Stack:**
> Biến cục bộ không phải lúc nào cũng nằm trên Stack. Trình biên dịch có quyền giữ biến cục bộ ngay trong thanh ghi lõi CPU (`R0–R12`) để tăng tốc, hoặc thậm chí tối ưu hóa bỏ hẳn biến nếu không cần cấp phát địa chỉ. Stack là cách bố trí thường gặp khi biến cần có địa chỉ trên bộ nhớ (ví dụ khi lấy `&x`) hoặc khi số lượng biến vượt quá số thanh ghi rảnh.

Bản đồ phân vùng bộ nhớ điển hình của một chương trình nhúng biên dịch cho STM32F407 được tổng hợp trên **Hình 3.3**:

<div align="center">

![Mô hình bố trí các phân vùng bộ nhớ Flash, SRAM và Ngoại vi trên STM32F407](../images/ch03/fig_03_3_memory_layout_stm32f4.png)

*Hình 3.3 – Mô hình bố trí điển hình các phân vùng bộ nhớ chương trình trên STM32F407: Flash (`.text`, `.rodata`), SRAM (`.data`, `.bss`, Heap, Stack) và không gian thanh ghi ngoại vi (Peripheral).*

</div>

> [!NOTE] **Cơ chế khởi tạo `.data` và `.bss` lúc Reset & Ví dụ kiểm chứng:**
> Giá trị khởi tạo của vùng `.data` được lưu trong ảnh firmware trên **Flash**; sau Reset, *Startup Code* sao chép chúng sang **SRAM**, đồng thời xóa sạch vùng `.bss` về `0` trước khi gọi `main()`. Với đoạn mã minh họa dưới đây, sinh viên cần phân loại `global_a`, `global_b`, `global_c`, `local_a`, `local_b`, dự đoán giá trị `local_b` sau 3 lần gọi (`= 3U`), rồi đối chiếu địa chỉ thực trên Debugger và tệp `.map`:
> ```c
> uint32_t global_a = 10U;         /* Global, .data */
> uint32_t global_b;               /* Global, .bss (= 0 sau Startup) */
> static uint32_t global_c = 20U;  /* File-scope static, .data */
> void Demo_Lifetime(void) {
>     uint32_t local_a = 5U;       /* Local automatic (Stack hoặc thanh ghi CPU) */
>     static uint32_t local_b = 0U;/* Local static (.bss, giữ giá trị giữa các lần gọi) */
>     local_b++;
>     (void)local_a;
> }
> ```

---

## 3.5 Con trỏ và địa chỉ bộ nhớ

Con trỏ (*Pointer*) là nền tảng trực tiếp của toàn bộ cơ chế truy cập thanh ghi trên STM32. Trước khi áp dụng cho địa chỉ thanh ghi phần cứng, ta xây dựng khái niệm con trỏ theo 5 bước cơ bản trên biến thông thường.

### 3.5.1 Biến, địa chỉ và khai báo con trỏ

**Bước 1 – Biến và toán tử lấy địa chỉ `&`:** Khi khai báo `uint32_t x = 10U;`, `x` là một đối tượng kiểu `uint32_t` chiếm 4 byte tại một địa chỉ trong bộ nhớ. Toán tử `&x` trả về địa chỉ bắt đầu của đối tượng đó.

**Bước 2 – Khai báo con trỏ:** Câu lệnh `uint32_t *ptr = &x;` gồm bốn thành phần rõ ràng:
- `uint32_t`: kiểu dữ liệu của đối tượng đích mà con trỏ sẽ đọc/ghi (quy định kích thước truy xuất là 4 byte).
- `*` (trong khai báo): xác nhận `ptr` là biến con trỏ.
- `ptr`: bản thân biến con trỏ (trên ARM Cortex-M4 32-bit, mọi con trỏ đều chiếm **4 byte** để lưu đủ địa chỉ 32-bit).
- `&x`: giá trị địa chỉ gán ban đầu cho `ptr`.

**Bước 3 – Phân biệt ba biểu thức `ptr`, `&ptr` và `*ptr`:**

| Biểu thức | Ý nghĩa chính xác | Ví dụ minh họa (theo Hình 3.4) |
|:---:|:---|:---|
| **`ptr`** | Giá trị **địa chỉ đích** đang lưu bên trong biến con trỏ | `0x2000 0004` (địa chỉ của `x`) |
| **`&ptr`** | Địa chỉ của **chính biến con trỏ `ptr`** trong bộ nhớ | `0x2000 000C` |
| **`*ptr`** | **Nội dung đối tượng** tại địa chỉ mà `ptr` đang trỏ tới (giải tham chiếu) | `10` (chính là giá trị của `x`) |

*Bảng 3.5 – Phân biệt ba biểu thức cơ bản khi thao tác với con trỏ.*

### 3.5.2 Thay đổi dữ liệu, chuyển hướng con trỏ và truyền con trỏ vào hàm

**Bước 4 – Phân biệt thay đổi dữ liệu (`*ptr = ...`) và chuyển hướng trỏ (`ptr = ...`):** Quan sát **Hình 3.4** (lưu ý các địa chỉ `0x2000 0004`, `0x2000 0008`, `0x2000 000C` là **địa chỉ minh họa** để dễ hình dung; thực tế vị trí biến cục bộ do trình biên dịch và Stack quyết định).

<div align="center">

![Nguyên lý biến con trỏ trong bộ nhớ SRAM, phép gán và truyền con trỏ vào hàm](../images/ch03/fig_03_3_pointer_memory_basics.png)

*Hình 3.4 – Nguyên lý biến con trỏ trên bộ nhớ SRAM minh họa (A), phân biệt phép thay đổi dữ liệu `*ptr = 25` với phép chuyển hướng `ptr = &y` (B), và cơ chế truyền con trỏ vào hàm để tác động trực tiếp lên ô nhớ gốc (C).*

</div>

Phép gán `*ptr = 25U;` giữ nguyên hướng trỏ của `ptr` nhưng ghi đè `25` vào ô nhớ của `x`. Ngược lại, phép gán `ptr = &y;` chỉ đổi địa chỉ lưu bên trong `ptr` sang `y` mà không làm thay đổi giá trị của `x`.

**Bước 5 – Truyền tham trị so với truyền con trỏ vào hàm:** Trong lập trình driver nhúng, hàm cấu hình cần ghi thay đổi vào biến gốc hoặc thanh ghi gốc của người gọi. Xét đối chiếu hai hàm dưới đây:

```c
/* Truyền tham trị (Pass-by-Value): chỉ sửa bản sao cục bộ, KHÔNG đổi biến gốc */
void Set_Value(uint32_t value) {
    value = 100U;
}

/* Truyền địa chỉ qua con trỏ (Pass-by-Pointer): ghi trực tiếp vào ô nhớ gốc */
void Set_Value_By_Pointer(uint32_t *pValue) {
    *pValue = 100U;
}

void Pointer_Basic_Demo(void) {
    uint32_t x = 10U;
    uint32_t y = 20U;
    uint32_t *ptr = &x;

    *ptr = 15U;               /* Đổi dữ liệu tại đích -> x trở thành 15 */
    ptr  = &y;                /* Chuyển hướng con trỏ sang y -> x vẫn là 15 */

    Set_Value(x);             /* Sau dòng này, x VẪN là 15 */
    Set_Value_By_Pointer(&x); /* Sau dòng này, x đổi thành 100 */
}
```

Khi đã hiểu cơ chế truyền con trỏ để sửa trực tiếp ô nhớ đích, ta có đủ nền tảng để tiếp cận từ khóa `volatile` và kỹ thuật ép kiểu địa chỉ thanh ghi phần cứng.

---

## 3.6 Từ khóa `volatile`, `const` và truy cập bộ nhớ

### 3.6.1 Bản chất chuẩn xác của từ khóa `volatile`

Trong ngôn ngữ C, **`volatile`** là một bộ chỉ định kiểu (*type qualifier*) gửi yêu cầu trực tiếp tới trình biên dịch: **phải bảo toàn đầy đủ các lần truy cập đọc/ghi quan sát được đến đối tượng `volatile` theo đúng thứ tự trong chương trình C, không được tùy tiện loại bỏ, gộp hoặc giữ lại giá trị cũ trong thanh ghi CPU như đối với biến thông thường**.

> [!IMPORTANT] **Hiểu đúng về `volatile` và giới hạn của nó:**
> - `volatile` điều khiển **hành vi tối ưu hóa của trình biên dịch**, không phải cơ chế tắt bộ nhớ đệm phần cứng (CPU Cache).
> - `volatile` **không bảo đảm tính nguyên tử (Atomicity)**: biểu thức như `flag++` hay `reg |= mask` vẫn gồm chuỗi nhiều lệnh *đọc – sửa – ghi* và vẫn có thể bị ngắt xen ngang làm hỏng dữ liệu.
> - `volatile` **không tạo cơ chế đồng bộ đa luồng** và không thay thế được đoạn găng khóa ngắt (`__disable_irq()`), thanh ghi ghi nguyên tử (`BSRR`) hay Mutex/Semaphore trong RTOS.

Ba tình huống cần dùng `volatile` trong lập trình STM32:
1. **Thanh ghi ngoại vi (Memory-Mapped I/O):** Giá trị trong `GPIOA->IDR`, `USART1->SR`, `TIM6->CNT` thay đổi bởi mạch phần cứng ngoài tầm quan sát của trình biên dịch.
2. **Biến chia sẻ giữa trình phục vụ ngắt (ISR) và luồng `main()`:** Hàm ngắt kích hoạt bất đồng bộ, nằm ngoài luồng gọi tuần tự của `main()`.
3. **Biến cờ trạng thái chia sẻ giữa các tác vụ:** Vẫn cần kết hợp thêm cơ chế đồng bộ thích hợp (Mutex, Atomic, Critical Section) khi có thao tác đọc–sửa–ghi hoặc cấu trúc nhiều trường.

### 3.6.2 Ví dụ phân tích tối ưu hóa và kiểm chứng bằng Disassembly

Xét hai phiên bản hàm chờ cờ sự kiện được cập nhật bởi một hàm ngắt nút nhấn:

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

Khi biên dịch ở mức tối ưu hóa cao (như `-O2`), vì thân vòng lặp `Wait_Normal()` không có câu lệnh nào ghi vào `flag_normal`, trình biên dịch có thể sinh mã máy chỉ đọc `flag_normal` **một lần duy nhất** trước vòng lặp rồi nhảy quẩn vô hạn ngay cả khi ISR đã ghi `flag_normal = 1U`. Một dạng mã hợp ngữ **có thể sinh ra** *(mã cụ thể phụ thuộc trình biên dịch GCC/ArmClang, phiên bản và cờ tối ưu)* minh họa sự khác biệt này:

```assembly
; Dạng mã có thể sinh ra với Wait_Normal ở mức -O2 (chỉ đọc 1 lần):
LDRB  R0, [R1]          ; Đọc flag_normal một lần duy nhất
CMP   R0, #0
LOOP_A:
BEQ   LOOP_A            ; Kẹt vô hạn nếu R0 == 0, không bao giờ đọc lại bộ nhớ!

; Dạng mã có thể sinh ra với Wait_Volatile ở mức -O2 (bảo toàn lệnh đọc mỗi vòng):
LOOP_B:
LDRB  R0, [R1]          ; Bảo toàn lệnh đọc lại đối tượng volatile mỗi chu kỳ lặp
CMP   R0, #0
BEQ   LOOP_B            ; Thoát ngay khi ISR cập nhật flag_vol = 1
```

> [!TIP] **Thí nghiệm Debugger bắt buộc (C3-11 & C3-12):**
> Sinh viên biên dịch hai hàm `Wait_Normal()` và `Wait_Volatile()` ở hai mức tối ưu **`-O0`** và **`-O2`**, mở cửa sổ **Disassembly** trên Keil MDK hoặc STM32CubeIDE, đối chiếu lệnh `LDRB` trong vòng lặp và giải thích vì sao `volatile` ngăn được lỗi vòng lặp vô hạn nhưng vẫn không làm `flag_vol++` trở thành thao tác nguyên tử.

### 3.6.3 Kết hợp `const`, `volatile` và con trỏ

Khi đọc tệp tiêu đề chuẩn CMSIS (`core_cm4.h`, `stm32f407xx.h`), người học sẽ gặp thường xuyên các macro `__I` (`volatile const`), `__O` (`volatile`) và `__IO` (`volatile`) kết hợp với con trỏ. Quy tắc đọc nhanh là đọc **từ tên biến sang trái**:

| Cách khai báo | Ý nghĩa chính xác | Trường hợp áp dụng trong CMSIS / Driver |
|:---|:---|:---|
| `uint32_t *p` | Con trỏ thông thường trỏ tới dữ liệu `uint32_t` thay đổi được | Con trỏ làm việc với biến/mảng RAM bình thường. |
| `const uint32_t *p` | Không được ghi sửa dữ liệu đích thông qua con trỏ `p` | Truyền mảng hằng hoặc bảng tra cứu vào hàm chỉ đọc. |
| `volatile uint32_t *p` | Đối tượng đích là `volatile`; bản thân `p` có thể đổi địa chỉ trỏ | Con trỏ duyệt qua nhiều thanh ghi ngoại vi liên tiếp. |
| `uint32_t * const p` | Địa chỉ lưu trong `p` cố định; dữ liệu tại đích thay đổi được | Con trỏ cố định gắn với một bộ đệm RAM duy nhất. |
| `volatile uint32_t * const p` | **Địa chỉ `p` cố định** và **đối tượng tại đích là `volatile`** | Gắn cố định một con trỏ vào đúng địa chỉ một thanh ghi phần cứng. |

*Bảng 3.6 – Phân biệt năm dạng khai báo kết hợp `const`, `volatile` và con trỏ.*

Ví dụ:

```c
volatile uint32_t * const pGPIOA_ODR = (volatile uint32_t *)0x40020014UL;
```

Ở khai báo trên, `pGPIOA_ODR` luôn cố định trỏ tới địa chỉ `0x4002 0014` (trình biên dịch báo lỗi nếu ta vô tình viết `pGPIOA_ODR = ...`), nhưng nội dung thanh ghi tại địa chỉ đó (`*pGPIOA_ODR`) vẫn đọc/ghi được và được bảo vệ bằng `volatile`.

---

## 3.7 Truy cập thanh ghi bằng con trỏ địa chỉ tuyệt đối

Khác với biến trên SRAM phải lấy địa chỉ bằng `&x`, mỗi thanh ghi ngoại vi của STM32F407 có địa chỉ vật lý cố định theo bảng *Memory Map* của RM0090 — ví dụ thanh ghi xuất dữ liệu `GPIOA_ODR` nằm tại `0x4002 0014` (`Base 0x4002 0000 + Offset 0x14`).

<div align="center">

![Từ hằng số địa chỉ đến điều khiển chân phần cứng bằng con trỏ ép kiểu](../images/ch03/fig_03_4_pointer_to_hardware_reg.png)

*Hình 3.5 – Quy trình 4 bước chuyển hằng địa chỉ hợp lệ `0x4002 0014` thành con trỏ `volatile uint32_t *` để thao tác thanh ghi `GPIOA_ODR` điều khiển chân `PA6`.*

</div>

Vì `0x40020014UL` ban đầu chỉ là một hằng nguyên 32-bit, ta ép kiểu thành con trỏ `volatile uint32_t *` rồi giải tham chiếu bằng `*`:

```c
#define GPIOA_ODR_ADDR   (0x40020014UL)   /* Địa chỉ xác minh theo RM0090 Rev 21 */

/* Cách 1: Con trỏ hằng trỏ tới thanh ghi volatile */
volatile uint32_t * const pGPIOA_ODR = (volatile uint32_t *)GPIOA_ODR_ADDR;
*pGPIOA_ODR |=  (1UL << 6);               /* Đặt bit 6 = 1 -> mức HIGH (3,3 V) trên PA6 */
*pGPIOA_ODR &= ~(1UL << 6);               /* Xóa bit 6 = 0 -> mức LOW  (0 V)   trên PA6 */

/* Cách 2: Đóng gói bằng macro giải tham chiếu */
#define MY_GPIOA_ODR     (*((volatile uint32_t *)GPIOA_ODR_ADDR))
MY_GPIOA_ODR |= (1UL << 6);
```

> [!WARNING] **Hai nguyên tắc an toàn khi thao tác qua địa chỉ tuyệt đối:**
> 1. **Chỉ truy cập địa chỉ đã xác minh trong RM0090:** Tuyệt đối không đọc/ghi thử vào địa chỉ tùy ý hoặc vùng Reserved vì có thể gây ngoại lệ `BusFault`/`HardFault` hoặc làm treo ngoại vi.
> 2. **Hiểu rõ bản chất đọc–sửa–ghi (Read-Modify-Write):** Câu lệnh `*pGPIOA_ODR |= (1UL << 6);` không phải một lệnh ghi đơn lẻ mà gồm 3 bước (đọc thanh ghi, sửa bit, ghi lại). Thao tác ghi vào `ODR` làm thay đổi mức logic ngõ ra theo đặc tính điện và thời gian đáp ứng của chân I/O. Với một số thanh ghi cờ có tác dụng phụ khi đọc/ghi, không dùng `|=`; riêng với GPIO, khi chỉ cần đặt hoặc xóa một chân độc lập, ta ưu tiên thanh ghi `BSRR` (học chi tiết ở Chương 4) để tránh Read-Modify-Write trên `ODR`.

---

## 3.8 Ánh xạ thanh ghi bằng cấu trúc `struct` và CMSIS-Device

Khai báo rời rạc hàng trăm macro địa chỉ tuyệt đối rất dễ nhầm lẫn và khó bảo trì. Chuẩn **CMSIS-Device** (`stm32f407xx.h`) đóng gói toàn bộ nhóm thanh ghi của mỗi ngoại vi vào một `struct` trong ngôn ngữ C rồi ánh xạ lên địa chỉ cơ sở phần cứng. Cần phân biệt rõ bốn thành phần trong biểu thức `GPIOA->ODR`:
- `struct`: từ khóa định nghĩa kiểu dữ liệu bản ghi của ngôn ngữ C (bản thân ngôn ngữ C không tự biết địa chỉ thanh ghi STM32).
- `GPIO_TypeDef`: tên kiểu cấu trúc do tệp `stm32f407xx.h` của **CMSIS-Device** định nghĩa mô tả bố trí 10 thanh ghi GPIO.
- `GPIOA`: macro con trỏ ép kiểu `((GPIO_TypeDef *)GPIOA_BASE)` trỏ tới địa chỉ cơ sở `0x4002 0000`.
- `->`: toán tử truy cập thành viên của `struct` thông qua con trỏ.

### 3.8.1 Cấu trúc thanh ghi liền kề và kiểm chứng bằng `offsetof`

Theo RM0090 Rev 21 (Chương 8, Bảng 40), 10 thanh ghi của cổng GPIO đều rộng 32 bit và nằm liên tiếp nhau cách đều đúng `+0x04` byte (`0x00` đến `0x24`), như minh họa trên **Hình 3.6**.

<div align="center">

![Ánh xạ cấu trúc GPIO_TypeDef lên không gian địa chỉ thanh ghi GPIOA](../images/ch03/fig_03_5_gpio_struct_memory_map.png)

*Hình 3.6 – Ánh xạ từng thành viên của cấu trúc thanh ghi GPIO (4 byte/thành viên) lên không gian địa chỉ phần cứng của `GPIOA` (`0x4002 0000` – `0x4002 0024`) theo RM0090.*

</div>

Khi tự viết cấu trúc mô phỏng để học cơ chế ánh xạ, ta dùng tiền tố **`MY_`** (`MY_GPIO_TypeDef`, `MY_GPIOA`) để **không xung đột tên** với `GPIO_TypeDef`/`GPIOA` đã có sẵn trong `stm32f4xx.h`. Đồng thời, mọi cấu trúc ánh xạ thanh ghi đều nên được **kiểm chứng tĩnh ngay lúc biên dịch** bằng `sizeof`, `offsetof` (`<stddef.h>`) và `_Static_assert` (chuẩn C11):

```c
#include <stddef.h>
#include <stdint.h>

/* Cấu trúc tự định nghĩa minh họa cơ chế ánh xạ (dùng tiền tố MY_ tránh trùng stm32f4xx.h) */
typedef struct {
    volatile uint32_t MODER;    /* Offset: 0x00 */
    volatile uint32_t OTYPER;   /* Offset: 0x04 */
    volatile uint32_t OSPEEDR;  /* Offset: 0x08 */
    volatile uint32_t PUPDR;    /* Offset: 0x0C */
    volatile uint32_t IDR;      /* Offset: 0x10 */
    volatile uint32_t ODR;      /* Offset: 0x14 */
    volatile uint32_t BSRR;     /* Offset: 0x18 */
    volatile uint32_t LCKR;     /* Offset: 0x1C */
    volatile uint32_t AFR[2];   /* Offset: 0x20 - 0x24 (AFRL và AFRH) */
} MY_GPIO_TypeDef;

/* Kiểm chứng độ lệch và kích thước ngay lúc biên dịch */
_Static_assert(offsetof(MY_GPIO_TypeDef, ODR) == 0x14U, "Sai offset thanh ghi ODR!");
_Static_assert(offsetof(MY_GPIO_TypeDef, AFR) == 0x20U, "Sai offset thanh ghi AFR!");
_Static_assert(sizeof(MY_GPIO_TypeDef) == 0x28U,        "Sai tong kich thuoc struct GPIO!");

#define MY_GPIOA  ((MY_GPIO_TypeDef *)0x40020000UL)

/* Trong dự án thật khi đã #include "stm32f4xx.h", dùng trực tiếp định nghĩa chuẩn CMSIS-Device:
 * GPIOA->BSRR = (1UL << 6);
 * uint32_t state = GPIOA->IDR;
 */
```

### 3.8.2 Trường `Reserved` giữ đúng độ lệch và phân biệt với Padding của Compiler

Trên nhiều ngoại vi (như khối `RCC` bắt đầu tại `0x4002 3800`), giữa các thanh ghi chức năng có các khoảng trống không sử dụng trong bản đồ địa chỉ RM0090 (**Hình 3.7**). Cần phân biệt rõ hai khái niệm khác nhau:
- **Padding của trình biên dịch (*Compiler padding*):** Các byte đệm ẩn mà trình biên dịch có thể tự chèn giữa các thành viên có kích thước khác nhau (ví dụ `uint8_t` đứng trước `uint32_t`) để bảo đảm căn chỉnh bộ nhớ (*alignment*).
- **Trường `Reserved` khai báo tường minh:** Các thành viên giả như `uint32_t RESERVED0;` hoặc `uint32_t RESERVED1[2];` do người thiết kế cấu trúc **chủ động khai báo** nhằm lấp đúng vùng địa chỉ trống của phần cứng để thanh ghi đứng sau rơi khớp đúng Offset.

<div align="center">

![Vai trò trường Reserved trong cấu trúc ánh xạ thanh ghi RCC](../images/ch03/fig_03_6_rcc_padding_memory_map.png)

*Hình 3.7 – Bản đồ thanh ghi khối RCC (`0x4002 3800` – `0x4002 3830`) minh họa vai trò trường khai báo tường minh `RESERVED0` và `RESERVED1[2]` để căn chỉnh đúng độ lệch `+0x30` của `RCC_AHB1ENR`.*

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
    uint32_t RESERVED0;              /* Offset: 0x1C (Trường Reserved 4 byte) */
    volatile uint32_t APB1RSTR;      /* Offset: 0x20 */
    volatile uint32_t APB2RSTR;      /* Offset: 0x24 */
    uint32_t RESERVED1[2];           /* Offset: 0x28 - 0x2C (Trường Reserved 8 byte) */
    volatile uint32_t AHB1ENR;       /* Offset: 0x30 (Khớp chính xác 0x4002 3830) */
} MY_RCC_TypeDef;

_Static_assert(offsetof(MY_RCC_TypeDef, AHB1ENR) == 0x30U, "Sai offset RCC_AHB1ENR!");
#define MY_RCC  ((MY_RCC_TypeDef *)0x40023800UL)
```

### 3.8.3 Cơ chế giải mã toán tử mũi tên `->`

Khi viết `GPIOA->ODR` (hoặc `MY_GPIOA->ODR`), trình biên dịch không tìm chuỗi tên `"ODR"` lúc chạy mà cộng tĩnh địa chỉ cơ sở với độ lệch thành viên ngay lúc biên dịch (`0x4002 0000 + 0x14 = 0x4002 0014`), rồi sinh lệnh truy xuất bộ nhớ tương ứng qua bus AHB1 (**Hình 3.8**). Cách tổ chức này vừa tường minh theo tên thanh ghi của RM0090, vừa không tốn thêm RAM cho biến con trỏ trung gian.

<div align="center">

![Cơ chế giải mã địa chỉ của toán tử mũi tên trong CMSIS](../images/ch03/fig_03_7_pointer_arrow_decode.png)

*Hình 3.8 – Cơ chế giải mã địa chỉ của toán tử mũi tên (`->`) từ mã nguồn C chuẩn CMSIS-Device xuống lệnh đọc/ghi thanh ghi phần cứng trên bus AHB1.*

</div>

---

## 3.9 Tính toán địa chỉ thanh ghi từ Base Address và Offset

Khi tra cứu tài liệu **RM0090 Rev 21**, ta áp dụng trực tiếp công thức gọn dùng xuyên suốt giáo trình:

$$\text{Register Address} = \text{Peripheral Base Address} + \text{Register Offset}$$

Ví dụ, với `GPIOA_BASE = 0x4002 0000` (bảng *Memory Map*, Chương 2 RM0090) và độ lệch `ODR = 0x14` (bảng *GPIO Register Map*, Chương 8 RM0090):

$$\text{Địa chỉ GPIOA ODR} = \text{0x4002 0000} + \text{0x14} = \text{0x4002 0014}$$

Để hiểu nguồn gốc của chính giá trị `Peripheral Base Address` bên trong tệp `stm32f407xx.h`, **Hình 3.9** phân rã theo mô hình phân cấp 4 tầng từ không gian 4 GB → vùng `Peripherals` (`0x4000 0000`) → trục bus (`AHB1`/`APB1`/`APB2`) → khối ngoại vi → từng thanh ghi cụ thể. Khi đã tra được `Peripheral Base Address` từ **Bảng 3.7**, ta chỉ cần cộng trực tiếp `Register Offset` mà không phải cộng lại cả 4 tầng.

<div align="center">

![Phóng to 4 cấp bản đồ địa chỉ ngoại vi STM32F407 từ không gian nhớ 4 GB đến RCC và GPIOA](../images/ch03/fig_03_8_periph_address_hierarchy.png)

*Hình 3.9 – Phóng to 4 tầng bản đồ bộ nhớ STM32F407 (RM0090): Không gian 4 GB → vùng `Peripherals` (`PERIPH_BASE`) → trục bus `AHB1` → bảng thanh ghi chi tiết của `RCC` (`0x4002 3800`) và `GPIOA` (`0x4002 0000`).*

</div>

| Trục Bus | Base Address của Bus | Ngoại vi | Offset so với Bus | Base Address của ngoại vi |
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

*Bảng 3.7 – Tra cứu nhanh Base Address các khối ngoại vi tiêu biểu trên STM32F407 theo RM0090 Rev 21 *(các dòng `USART1/2`, `ADC1` chỉ dùng để minh họa cách tra bảng Memory Map; nội dung lập trình ngoại vi này thuộc Giai đoạn 3).*

---

## 3.10 Các phép toán bit và thao tác trường bit (Bit Field)

Một thanh ghi 32-bit của STM32F407 chứa nhiều bit hoặc nhóm bit điều khiển các chân/tính năng khác nhau. Nếu dùng phép gán trực tiếp `GPIOA->MODER = (1U << 12);`, toàn bộ 30 bit còn lại (bao gồm cả cấu hình chân SWD `PA13/PA14`) sẽ bị xóa về `0`. Vì vậy ta phải dùng kỹ thuật **mặt nạ bit (*Bit-masking*)** để chỉ tác động đúng bit mục tiêu.

### 3.10.1 Sáu phép thao tác bit và trường bit chuẩn

| STT | Phép thao tác | Cú pháp chuẩn C (kiểu không dấu) | Mục đích & Ví dụ áp dụng |
|:-:|:---|:---|:---|
| **a** | **Đặt 1 bit (SET)** | `reg \|= (1U << bit);` | Bật xung `GPIOA`: `RCC->AHB1ENR \|= (1U << 0);` |
| **b** | **Xóa 1 bit (CLEAR)** | `reg &= ~(1U << bit);` | Chọn Push-Pull cho `PA6`: `GPIOA->OTYPER &= ~(1U << 6);` |
| **c** | **Đảo 1 bit (TOGGLE)** | `reg ^= (1U << bit);` | Đảo nhanh mức logic trong ví dụ đơn giản: `GPIOA->ODR ^= (1U << 6);` *(lưu ý là phép đọc–sửa–ghi)* |
| **d** | **Kiểm tra 1 bit (CHECK)** | `if ((reg & (1U << bit)) != 0U)` | Đọc nút `WK_UP` (`PA0`): `if ((GPIOA->IDR & (1U << 0)) != 0U)` |
| **e** | **Xóa trường nhiều bit** | `reg &= ~(mask << pos);` | Xóa trường 2-bit `PA6` trong `MODER`: `GPIOA->MODER &= ~(3U << 12);` |
| **f** | **Cập nhật trường bit** | `reg = (reg & ~(mask << pos)) \| ((val & mask) << pos);` | Xóa trường cũ rồi nạp giá trị mới trong cùng biểu thức chuẩn (giống macro `MODIFY_REG` của HAL) |

*Bảng 3.8 – Sáu phép toán bit và trường bit nền tảng dùng xuyên suốt các chương ngoại vi STM32.*

### 3.10.2 Cấu hình trường nhiều bit (`Bit Field`): Giải mã `GPIOA->MODER` cho chân `PA6`

Các thanh ghi như `MODER`, `OSPEEDR`, `PUPDR` sử dụng **2 bit liên tiếp** cho mỗi chân `Pin` (`0..15`). Bốn mã nhị phân của trường 2-bit trong `MODER` quy định chế độ chân: `00` (Input), `01` (General-purpose Output), `10` (Alternate Function), `11` (Analog).

Vị trí bắt đầu trường bit của chân thứ `Pin` được tính theo công thức:

$$\text{Position} = \text{Pin} \times 2$$

Với chân **`PA6`** ($\text{Pin} = 6$):
- Vị trí trường bit: $\text{Position} = 6 \times 2 = 12$ → trường 2-bit nằm tại **`MODER[13:12]`**.
- Mặt nạ 2 bit: `3U` (`0b11`) dịch trái 12 bit → `3U << 12` (`0x0000 3000`).
- Quy trình hai bước bắt buộc (**Hình 3.10**): xóa sạch trường `[13:12]` về `00` trước, rồi mới nạp mã `01` (`Output`) để tránh tình huống trường cũ đang là `10` (`AF`) bị OR thành `11` (`Analog`)!

```c
GPIOA->MODER &= ~(3U << (6U * 2U));   /* Bước 1: Xóa sạch bit [13:12] về 00, giữ nguyên 30 bit khác */
GPIOA->MODER |=  (1U << (6U * 2U));   /* Bước 2: Ghi mã 01 (Output) vào bit [13:12] */
```

<div align="center">

![Minh họa 4 bước xóa và nạp trường 2-bit MODER[13:12] của chân PA6 trên thanh ghi 32-bit](../images/ch03/fig_03_10_bit_field_moder_pa6.png)

*Hình 3.10 – Quá trình xóa và cập nhật trường 2-bit `MODER[13:12]` của chân `PA6` trên thanh ghi 32-bit `GPIOA->MODER` mà vẫn bảo toàn nguyên vẹn 30 bit còn lại.*

</div>

> [!CAUTION] **Không phải mọi thanh ghi đều dùng `|=` hoặc `&= ~` an toàn:**
> - **Thanh ghi xóa cờ bằng cách ghi 1 (`W1C` / `rc_w1`):** Ví dụ `EXTI->PR` ở Chương 6. Nếu viết `EXTI->PR |= (1U << 3);`, CPU sẽ đọc mọi cờ khác đang bằng `1` rồi ghi trả `1` khiến các ngắt đang chờ khác bị xóa oan. Với thanh ghi `W1C`, bắt buộc gán trực tiếp `EXTI->PR = (1U << 3);`.
> - **Thanh ghi SET/RESET độc lập (`BSRR`):** Trong Chương 4, ghi trực tiếp `GPIOA->BSRR = (1U << 6);` hoặc `GPIOA->BSRR = (1U << 22);` thực hiện bằng một lệnh ghi đơn không cần đọc–sửa–ghi `ODR`.

---

## 3.11 Tổ chức chương trình nhiều mô-đun (`.h` và `.c`)

Khi dự án tăng lên nhiều ngoại vi (LED, nút nhấn, Timer, UART), viết dồn toàn bộ mã vào `main.c` khiến chương trình khó đọc, khó gỡ lỗi và không thể tái sử dụng. Một dự án C nhúng chuẩn được tổ chức theo các nguyên tắc sau:

1. **Phân biệt khai báo (*Declaration*) và định nghĩa (*Definition*):** Khai báo nguyên mẫu hàm `void LED_Init(void);` chỉ báo cho trình biên dịch biết tên, tham số và kiểu trả về; còn định nghĩa hàm chứa phần thân mã thực thi và chỉ được xuất hiện **một lần duy nhất** trong dự án.
2. **Vai trò cặp tệp `.h` và `.c`:** Tệp tiêu đề (`.h` – *Header*) công bố giao diện của mô-đun (nguyên mẫu hàm, kiểu `struct`, hằng `#define`); tệp nguồn (`.c` – *Source*) chứa phần cài đặt chi tiết và các biến nội bộ (`static`).
3. **Cơ chế tiền xử lý `#include` và Header Guard:** Khi biên dịch một tệp `.c`, bộ tiền xử lý sao chép nguyên văn nội dung tệp `.h` vào tệp `.c` đó tạo thành một **đơn vị biên dịch (*Translation Unit*)** độc lập. **Header Guard** (`#ifndef / #define / #endif`) có tác dụng **ngăn nội dung cùng một tệp `.h` bị chèn lặp lại nhiều lần trong cùng một đơn vị biên dịch** (chẳng hạn khi `main.c` nạp cả `app.h` và `led.h`, mà `app.h` lại nạp `led.h`), giúp tránh lỗi biên dịch định nghĩa trùng kiểu dữ liệu — chứ không phải để ngăn nhiều tệp `.c` khác nhau cùng dùng một tệp `.h`.
4. **Phân biệt biến `global`, `static` cấp file và `extern`:**
   - Định nghĩa biến toàn cục (cấp phát RAM duy nhất 1 lần trong tệp `.c`): `uint32_t g_counter = 0U;`
   - Khai báo tham chiếu trong tệp `.h` để tệp `.c` khác truy cập: `extern uint32_t g_counter;`
   - Biến nội bộ chỉ dùng riêng trong một tệp `.c`: `static uint32_t s_private_state = 0U;`
   - *Khuyến nghị thiết kế:* Hạn chế chia sẻ biến toàn cục tràn lan qua `extern`; nên giữ biến là `static` trong tệp `.c` và cung cấp hàm giao tiếp (`Get`/`Set`) trong tệp `.h`.
5. **Quá trình biên dịch (*Compile*) và liên kết (*Link*):** Trình biên dịch dịch độc lập từng tệp `.c` thành tệp đối tượng `.o`; sau đó bộ liên kết (*Linker*) ghép toàn bộ các tệp `.o`, mã khởi động `startup_stm32f407xx.s` và phân bổ địa chỉ bộ nhớ theo *Linker Script* để tạo tệp firmware `.elf`/`.hex` (**Hình 3.11**).

<div align="center">

![Sơ đồ tổ chức dự án đa mô-đun gồm main.c, led.c/h, button.c/h qua quá trình Compile và Link](../images/ch03/fig_03_11_modular_compile_link.png)

*Hình 3.11 – Sơ đồ tổ chức dự án nhúng đa mô-đun (`main.c`, `led.h/.c`, `button.h/.c`), cơ chế tiền xử lý `#include` và quy trình biên dịch độc lập – liên kết tạo tệp firmware.*

</div>

---

## 3.12 Ví dụ tổng hợp Bare-metal trên STM32F407 (4 cấp độ tăng tiến)

Các ví dụ dưới đây sử dụng trực tiếp tệp tiêu đề chuẩn **CMSIS-Device** (`#include "stm32f4xx.h"`) trên **Kit F4VE** (`LED1 = PA6`, `LED2 = PA7` tích cực mức thấp Active-Low; `WK_UP = PA0` tích cực mức cao Active-High). Để tránh bước nhảy quá lớn, bài toán được tách dần thành 4 cấp độ.

### 3.12.1 Cấp độ 1 – Điều khiển một LED (`PA6`) bằng thao tác bit và `BSRR`

Tập trung vào 3 thao tác tối thiểu: cấp xung clock (kèm lệnh đọc lại `(void)RCC->AHB1ENR;` bảo đảm đồng bộ trễ bus theo RM0090), nạp sẵn mức tắt `HIGH` qua `BSRR` trước khi đổi chế độ để tránh nháy LED giả, rồi cấu hình trường 2-bit `MODER[13:12] = 01`:

```c
#include "stm32f4xx.h"

int main(void) {
    /* 1. Bật clock cho GPIOA (Bit 0 của RCC_AHB1ENR) và đọc lại để đồng bộ bus */
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* 2. Nạp sẵn mức HIGH (tắt LED1 Active-Low) qua BSRR bit 6 (BS6) trước khi đổi sang Output */
    GPIOA->BSRR = (1UL << 6);

    /* 3. Cấu hình PA6 làm General-Purpose Output (MODER[13:12] = 01) và Push-Pull (OTYPER6 = 0) */
    GPIOA->MODER  &= ~(3UL << (6U * 2U));
    GPIOA->MODER  |=  (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6);

    /* 4. Bật sáng LED1 bằng cách kéo PA6 xuống LOW qua BSRR bit 22 (BR6 = 6 + 16) */
    GPIOA->BSRR = (1UL << (6U + 16U));

    while (1) { }
}
```

### 3.12.2 Cấp độ 2 – Đọc trạng thái nút nhấn `WK_UP` (`PA0`) từ thanh ghi `IDR`

Đọc mức logic trên chân `PA0` bằng phép AND với mặt nạ `(1UL << 0)` và lưu vào biến `volatile bool` để quan sát trực tiếp trên cửa sổ *Watch / Live Expressions* của Debugger:

```c
#include <stdbool.h>
#include "stm32f4xx.h"

volatile bool g_btn_pressed = false;

int main(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* Cấu hình PA0 làm Input (MODER[1:0] = 00) và bật Pull-down nội (PUPDR[1:0] = 10) */
    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));

    while (1) {
        g_btn_pressed = ((GPIOA->IDR & (1UL << 0)) != 0UL);
    }
}
```

### 3.12.3 Cấp độ 3 – Kết hợp nút nhấn `PA0` điều khiển LED `PA6`

Ghép Cấp độ 1 và Cấp độ 2: khi nhấn `WK_UP` (`IDR[0] == 1`) thì kéo `PA6` xuống mức thấp (`BSRR` bit `22`) để bật sáng LED1; khi nhả nút thì kéo `PA6` lên mức cao (`BSRR` bit `6`) để tắt LED1:

```c
#include "stm32f4xx.h"

int main(void) {
    RCC->AHB1ENR |= (1UL << 0);
    (void)RCC->AHB1ENR;

    /* PA0: Input + Pull-down (Active-High) */
    GPIOA->MODER &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR &= ~(3UL << (0U * 2U));
    GPIOA->PUPDR |=  (2UL << (0U * 2U));

    /* PA6: Tắt sẵn -> Output Push-Pull (Active-Low) */
    GPIOA->BSRR   =  (1UL << 6);
    GPIOA->MODER &= ~(3UL << (6U * 2U));
    GPIOA->MODER |=  (1UL << (6U * 2U));
    GPIOA->OTYPER &= ~(1UL << 6);

    while (1) {
        if ((GPIOA->IDR & (1UL << 0)) != 0UL) {
            GPIOA->BSRR = (1UL << (6U + 16U));   /* Nhấn WK_UP -> Bật sáng LED1 */
        } else {
            GPIOA->BSRR = (1UL << 6);            /* Nhả WK_UP  -> Tắt LED1 */
        }
    }
}
```

| Trạng thái nút `WK_UP` (`PA0`) | Bit `GPIOA->IDR[0]` | Lệnh ghi `GPIOA->BSRR` | Bit `GPIOA->ODR[6]` | Trạng thái LED1 (`D1`, Active-Low) |
|:---:|:---:|:---:|:---:|:---:|
| Không nhấn | `0` | `1UL << 6` (Set `PA6` = `3,3 V`) | `1` | **Tắt** |
| Đang nhấn | `1` | `1UL << 22` (Reset `PA6` = `0 V`) | `0` | **Sáng** |

*Bảng 3.9 – Bảng đối chiếu trạng thái tín hiệu vào/ra của ví dụ `PA0 → PA6` (chương trình này đọc mức logic tức thời, chưa có lọc dội phím; kỹ thuật chống dội phím phi khóa học ở Chương 4).*

### 3.12.4 Cấp độ 4 – Tách chương trình thành các mô-đun `.h` / `.c`

Tách mã điều khiển phần cứng thành hai mô-đun độc lập `led` và `button` để `main.c` chỉ gọi các hàm giao diện ở mức ngữ nghĩa cao:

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

    GPIOA->BSRR    = (1UL << LED1_PIN) | (1UL << LED2_PIN);              /* Tắt sẵn cả 2 LED */
    GPIOA->MODER  &= ~((3UL << (LED1_PIN * 2U)) | (3UL << (LED2_PIN * 2U)));
    GPIOA->MODER  |=  ((1UL << (LED1_PIN * 2U)) | (1UL << (LED2_PIN * 2U)));
    GPIOA->OTYPER &= ~((1UL << LED1_PIN) | (1UL << LED2_PIN));
}

void LED1_On(void)     { GPIOA->BSRR = (1UL << (LED1_PIN + 16U)); }      /* Mức 0: Sáng */
void LED1_Off(void)    { GPIOA->BSRR = (1UL << LED1_PIN); }              /* Mức 1: Tắt */
void LED2_Toggle(void) { GPIOA->ODR ^= (1UL << LED2_PIN); }              /* Minh họa RMW đơn giản */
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

## 3.13 Tóm tắt chương, Tiêu chí năng lực và Câu hỏi ôn tập

### 3.13.1 Tóm tắt kiến thức trọng tâm và tiêu chí hoàn thành

Sau khi kết thúc Chương 3, người học phải giải mã trọn vẹn ý nghĩa từng thành phần của một câu lệnh cấu hình thanh ghi chuẩn như `GPIOA->MODER &= ~(3U << (6U * 2U));` và đáp ứng đầy đủ 10 tiêu chí năng lực cốt lõi sau:

| Năng lực | Yêu cầu đầu ra cần chứng minh |
|:---|:---|
| **C cơ bản** | Đọc và viết chương trình C có hàm, điều kiện, vòng lặp, mảng và phân biệt toán tử logic/bit. |
| **Kiểu dữ liệu** | Chọn đúng kiểu `<stdint.h>`, `<stdbool.h>` và giải thích lưu trữ Little-Endian 4 byte. |
| **Bộ nhớ** | Phân biệt `Scope` và `Storage duration`; giải thích `.text`, `.rodata`, `.data`, `.bss`, Heap, Stack. |
| **Con trỏ** | Phân biệt `ptr`, `&ptr`, `*ptr`; đọc/ghi qua con trỏ và truyền địa chỉ vào hàm. |
| **`volatile` & `const`** | Giải thích đúng vai trò `volatile` với compiler, giới hạn không atomic, và các dạng con trỏ `const`/`volatile`. |
| **Địa chỉ thanh ghi** | Tính địa chỉ thanh ghi từ `Peripheral Base Address + Register Offset` theo RM0090. |
| **Ánh xạ `struct`** | Xây dựng `MY_GPIO_TypeDef`/`MY_RCC_TypeDef`, phân biệt `Reserved` với padding và kiểm chứng bằng `offsetof`/`_Static_assert`. |
| **Thao tác trường bit** | Thực hiện thành thạo `SET`, `CLEAR`, `TOGGLE`, `CHECK` và cập nhật trường nhiều bit (`Bit Field`). |
| **Debugger** | Quan sát địa chỉ/nội dung biến trên cửa sổ *Memory*, *Watch* và đối chiếu *Disassembly* ở `-O0`/`-O2`. |
| **Tổ chức mã nguồn** | Tách chương trình thành các mô-đun `.h`/`.c` đúng cơ chế Header Guard và `extern`. |

*Bảng 3.10 – Tiêu chí đánh giá năng lực hoàn thành Chương 3 trước khi bước sang Chương 4 (GPIO).*

### 3.13.2 Câu hỏi ôn tập và phân tích

1. Phân biệt bốn khái niệm: **Bare-metal**, lập trình mức thanh ghi, **CMSIS-Device** và **HAL**. Vì sao không nên khẳng định mã Bare-metal luôn thực thi trong 1 chu kỳ xung nhịp?
2. Cho `uint32_t value = 0x12345678U;` lưu từ địa chỉ minh họa `0x2000 0010` trên Cortex-M4 Little-Endian. Liệt kê giá trị tại từng địa chỉ `0x2000 0010` đến `0x2000 0013`.
3. Phân biệt `Scope` và `Storage duration` của 3 biến: `uint32_t a;`, `static uint32_t b;` (ngoài hàm) và `static uint32_t c;` (trong hàm). Biến cục bộ thông thường có bắt buộc luôn nằm trên Stack không?
4. Giải thích vì sao thiếu `volatile` có thể làm vòng lặp chờ cờ ngắt bị treo khi biên dịch ở `-O2`, và giải thích vì sao `volatile uint32_t cnt;` vẫn không làm phép `cnt++` trở thành thao tác nguyên tử.
5. Phân biệt sự khác nhau giữa `const uint32_t *p`, `uint32_t * const p` và `volatile uint32_t * const p`.
6. Giải mã đầy đủ từng thành phần của hai câu lệnh sau (gồm `GPIOA`, `->`, `MODER`, `6U * 2U`, `3U`, `~`, `&=`, `|=` và tác động lên phần cứng):
   ```c
   GPIOA->MODER &= ~(3U << (6U * 2U));
   GPIOA->MODER |=  (1U << (6U * 2U));
   ```
7. Phân biệt *Compiler padding* với trường `Reserved` khai báo tường minh trong `MY_RCC_TypeDef`. Vai trò của `_Static_assert(offsetof(...))` là gì?
8. Giải thích đúng bản chất của **Header Guard** theo khái niệm đơn vị biên dịch (*Translation Unit*) và phân biệt `extern uint32_t g_x;` với `uint32_t g_x = 0U;`.

---

## 3.14 Bài tập vận dụng và thực hành Debugger (`C3-01` đến `C3-24`)

Các bài từ **`C3-01` đến `C3-19`** thực hiện trên biến thông thường hoặc cấu trúc thanh ghi giả lập (trên SRAM) để kiểm chứng tư duy ngôn ngữ C độc lập trước; từ **`C3-20` đến `C3-24`** mới kết nối và kiểm chứng trực tiếp trên phần cứng Kit STM32F407VET6 (F4VE).

Để vừa vặn với **thời lượng 2 buổi (Buổi 02 và Buổi 03)** mà không gây quá tải, 24 bài tập được phân loại rõ vai trò triển khai như sau:

| Phân loại thực hiện | Mã bài tập | Mục tiêu kiểm soát tiến độ |
| :--- | :---: | :--- |
| **Làm tại lớp – Buổi 02** *(Bắt buộc)* | `C3-01`, `C3-05`, `C3-07`, `C3-09`, `C3-10`, `C3-11` | Nắm chắc hệ cơ số, hàm bit cơ bản, con trỏ trên biến thường, quan sát Memory/Watch và tác dụng của `volatile` ở `-O2`. |
| **Làm tại lớp – Buổi 03** *(Bắt buộc)* | `C3-15`, `C3-17`, `C3-18`, `C3-19`, `C3-20`, `C3-24` | Thành thạo cập nhật trường 2-bit bảo toàn bit SWD, tính địa chỉ `Base + Offset`, `struct` + `offsetof`, truy cập `GPIOA` và kiểm chứng SFRs. |
| **Tự học ở nhà** *(Củng cố)* | `C3-02`, `C3-03`, `C3-04`, `C3-06`, `C3-08`, `C3-12`, `C3-13`, `C3-14`, `C3-16` | Tự luyện trước/sau buổi học để lấp lỗ hổng cú pháp C, Little-Endian và phân tích Disassembly. |
| **Bài đánh giá / Nộp chấm điểm** | `C3-17`, `C3-19`, `C3-21`–`C3-24` *(và bài kiểm tra đầu ra cuối mục)* | Đánh giá khả năng tổ chức mô-đun `.h/.c`, thao tác trường bit không phá cấu hình chân khác và đọc chứng cứ Debugger. |

### Nhóm 1 – Bài tập C cơ bản (`C3-01` đến `C3-05`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-01** | Chuyển đổi hệ cơ số | Cho các số thập phân `12`, `45`, `168`, `4095`; biểu diễn sang dạng nhị phân và hệ thập lục phân (Hex). |
| **C3-02** | Kiểu dữ liệu & miền giá trị | Dùng toán tử `sizeof()` kiểm tra kích thước của `bool`, `uint8_t`, `int16_t`, `uint32_t`, `uint64_t`, `uint32_t *` trên STM32F407. |
| **C3-03** | Rẽ nhánh điều kiện | Viết hàm kiểm tra mã chế độ `mode` (`0..3`) bằng `switch-case` trả về mức ưu tiên tương ứng. |
| **C3-04** | Vòng lặp & mảng | Viết hàm dùng vòng lặp `for` duyệt mảng 8 phần tử `uint16_t`, tìm giá trị lớn nhất và tính trung bình cộng. |
| **C3-05** | Hàm thao tác bit cơ bản | Viết 3 hàm `SetBit(uint32_t val, uint8_t bit)`, `ClearBit(...)`, `CheckBit(...)` (trả về `bool`); thử với `val = 0x0000 00A5U` và giải thích kết quả bằng nhị phân. |

### Nhóm 2 – Bài tập biểu diễn bộ nhớ và con trỏ (`C3-06` đến `C3-10`)

| Mã | Chủ đề | Yêu cầu thực hiện & Minh chứng Debugger |
|:-:|:---|:---|
| **C3-06** | Địa chỉ biến & Little-Endian | Khai báo `volatile uint32_t val = 0x12345678U;` và lưu địa chỉ vào `uintptr_t addr = (uintptr_t)&val;`. |
| **C3-07** | Đọc/ghi qua con trỏ | Khai báo `uint32_t x = 10U; uint32_t *ptr = &x;`, đổi `x` thành `55U` thông qua `*ptr`. |
| **C3-08** | Chuyển hướng con trỏ | Tạo thêm `y = 20U;`, chuyển `ptr = &y;` rồi ghi `*ptr = 99U;`; kiểm chứng `x` không đổi. |
| **C3-09** | Truyền địa chỉ vào hàm | Viết hàm `void Swap_U32(uint32_t *a, uint32_t *b)` hoán đổi hai biến gốc và đối chiếu với bản truyền tham trị. |
| **C3-10** | Quan sát bộ nhớ Debugger | Mở cửa sổ **Memory** và **Watch** (*Keil MDK*) hoặc **Memory Browser** và **Expressions** (*STM32CubeIDE*) cho `C3-06..C3-09`; nộp ảnh chụp chú thích rõ: địa chỉ biến, 4 byte Little-Endian, giá trị `ptr` và `&ptr`. |

### Nhóm 3 – Bài tập `volatile` và tối ưu hóa trình biên dịch (`C3-11` đến `C3-14`)

| Mã | Chủ đề | Yêu cầu thực hiện & Phân tích |
|:-:|:---|:---|
| **C3-11** | So sánh `-O0` và `-O2` | Biên dịch hai hàm `Wait_Normal()` và `Wait_Volatile()` (Mục 3.6.2) ở hai cấu hình tối ưu `-O0` và `-O2`. |
| **C3-12** | Quan sát Disassembly | Mở cửa sổ **Disassembly**, chụp và đối chiếu lệnh đọc bộ nhớ (`LDRB`) trong vòng lặp của cả hai phiên bản. |
| **C3-13** | Biến chia sẻ ISR | Giải thích kịch bản vì sao chương trình chạy đúng ở `-O0` nhưng lại treo cứng khi chuyển sang `-O2` nếu quên `volatile`. |
| **C3-14** | Giới hạn tính nguyên tử | Phân tích mã Assembly của `g_vol_counter++;` để chứng minh `volatile` vẫn sinh chuỗi `LDR → ADD → STR` (không nguyên tử). |

### Nhóm 4 – Bài tập thanh ghi giả lập và thao tác trường bit (`C3-15` đến `C3-19`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-15** | SET / CLEAR / TOGGLE | Trên biến giả lập `uint32_t sim_reg = 0x0000 0000U;`, lần lượt bật bit `0`, `6`, `7`, đảo bit `6`, xóa bit `7` và kiểm chứng giá trị Hex từng bước. |
| **C3-16** | Tạo mặt nạ trường 2-bit | Viết macro `PIN_MASK_2BIT(pin)` và `PIN_VAL_2BIT(pin, mode)` tạo đúng mặt nạ 2-bit cho bất kỳ chân `0..15`. |
| **C3-17** | Cập nhật trường bit an toàn | Cho thanh ghi giả lập `sim_moder = 0xA800 2004U;` (trong đó `PA6` đang ở `10b`). Cập nhật `PA6` sang `01b` và `PA7` sang `01b`; chứng minh 28 bit còn lại (gồm cả `0xA800...` của chân SWD và `PA1`) không hề bị thay đổi. |
| **C3-18** | Tra RM0090 tính địa chỉ | Từ Bảng 3.7 và RM0090 Rev 21: (a) Tìm địa chỉ `GPIOA_MODER`, `IDR`, `ODR`, `BSRR`; (b) Tìm địa chỉ `GPIOD_ODR` (`GPIOD_BASE = 0x4002 0C00`, Offset `0x14` → `0x4002 0C14`); (c) Cho `0x4002 3830` và `RCC_BASE = 0x4002 3800`, tìm Offset và tên thanh ghi. |
| **C3-19** | Ánh xạ `struct` & `offsetof` | Khai báo `MY_GPIO_TypeDef` và `MY_RCC_TypeDef`, viết các câu lệnh `_Static_assert(offsetof(...))` cho `IDR`, `ODR`, `BSRR`, `AFR`, `AHB1ENR` và biên dịch kiểm chứng. |

### Nhóm 5 – Bài tập tổng hợp trên phần cứng STM32F407 và Debugger (`C3-20` đến `C3-24`)

| Mã | Chủ đề | Yêu cầu thực hiện |
|:-:|:---|:---|
| **C3-20** | Truy cập địa chỉ thanh ghi | Dùng con trỏ địa chỉ tuyệt đối (đã xác minh từ `C3-18`) cấp xung `GPIOA`, cấu hình `PA6` Output và bật/tắt LED1 bằng `BSRR` (giải thích vì sao không ghi đè toàn bộ `ODR`). |
| **C3-21** | Xây dựng mô-đun LED | Tổ chức cặp tệp `led.h` / `led.c` điều khiển cả hai LED onboard `D1 (PA6)` và `D3 (PA7)` (Active-Low, khởi tạo tắt sẵn tránh lóe sáng). |
| **C3-22** | Xây dựng mô-đun Button | Tổ chức cặp tệp `button.h` / `button.c` đọc `WK_UP (PA0)` (Active-High, Pull-down) trả về `bool`. |
| **C3-23** | Tích hợp LED & Button | Ghép trong `main.c`: giữ `WK_UP` bật sáng `D1` tắt `D3`; nhả `WK_UP` bật sáng `D3` tắt `D1`. |
| **C3-24** | Kiểm chứng toàn diện Debugger | Đặt Breakpoint trong `main()`, mở *System Viewer / SFRs* kiểm chứng `RCC->AHB1ENR`, `GPIOA->MODER`, `GPIOA->PUPDR`, `GPIOA->IDR`, `GPIOA->ODR` trước và sau từng dòng lệnh cấu hình. |

> [!NOTE] **Định hướng bài kiểm tra đánh giá đầu ra Chương 3 (không cần kit phần cứng):**
> Sinh viên nhận một biến cấu trúc thanh ghi giả lập `MY_GPIO_TypeDef sim_gpioa = { .MODER = 0xA8000000U };` trên SRAM, viết các hàm cấu hình trường 2-bit `MODER`/`PUPDR` và hàm thao tác bit thông qua con trỏ `MY_GPIO_TypeDef *`, sau đó chạy trên Debugger và chứng minh trên cửa sổ *Watch/Memory* rằng đúng các bit đích thay đổi còn các bit chân SWD (`0xA800 0000`) được bảo toàn tuyệt đối.

---

## 3.15 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21, June 2024): STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 2 (Memory and bus architecture), Chapter 7 (RCC for STM32F405xx/07xx) & Chapter 8 (General-purpose I/Os – Table 40).
2. STMicroelectronics, *PM0214 Programming Manual: STM32 Cortex-M4 MCUs and MPUs programming manual*, Section 2.2 (Memory model – Little-endian format).
3. ARM Limited, *Cortex Microcontroller Software Interface Standard (CMSIS)* — CMSIS-Core & CMSIS-Device Documentation.
4. ISO/IEC, *ISO/IEC 9899:1999 / ISO/IEC 9899:2011 (C99 / C11 Standard)* — `<stdint.h>`, `<stdbool.h>`, `volatile`, `offsetof`, `_Static_assert`.
5. STMicroelectronics, *STM32F407xx Datasheet (DS8626)*, Section 4 (Memory mapping).
6. Michael Barr, *Embedded C Coding Standard*, Barr Group, 2018.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [[Chương 02 - Quản lý xung nhịp hệ thống Clock Tree và Khởi động|← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [[Chương 04 - Cổng vào ra đa năng GPIO và Điều khiển cơ bản|Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →]]

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_03 #bare_metal #stdint #stdbool #little_endian #volatile #const #con_tro #struct_mapping #offsetof #cmsis #bit_field #header_guard #debugger #kit_f4ve #rm0090
