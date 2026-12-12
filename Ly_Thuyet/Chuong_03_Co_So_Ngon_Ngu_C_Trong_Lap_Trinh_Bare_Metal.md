> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)

---

# Chương 3: Cơ sở ngôn ngữ C trong lập trình Bare-Metal (Thanh ghi)


> [!NOTE]
> **Tóm tắt nội dung chương:**
> Bản chất của lập trình tầng thấp Bare-metal trên kiến trúc 32-bit; đối chiếu không gian địa chỉ phẳng của STM32 với vùng SFR của 8051; chuẩn hóa kiểu dữ liệu số nguyên kích thước cố định theo `<stdint.h>`; phân vùng bộ nhớ và phạm vi biến (Global, Local, Static); bản chất cốt tử của từ khóa `volatile` trong chống tối ưu hóa trình biên dịch; kỹ thuật con trỏ can thiệp ô nhớ phần cứng; mô hình ánh xạ cấu trúc (Struct Pointer Mapping) theo chuẩn CMSIS; công thức tính địa chỉ tuyệt đối từ Base Address và Register Offset; kỹ thuật mặt nạ bit (Bit-masking: SET, CLEAR, TOGGLE, CHECK bit); quy chuẩn tổ chức dự án đa mô-đun với cặp file `.h`/`.c` và cơ chế Header Guard; và bài toán ứng dụng Bare-metal hoàn chỉnh điều khiển nút bấm PA0 và LED Onboard PA6 trên Kit STM32F407VET6.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Trình bày được bản chất của phương pháp lập trình Bare-metal và giải thích tại sao vi điều khiển 32-bit Cortex-M4 quản lý thanh ghi qua không gian địa chỉ phẳng Memory-Mapped I/O.
> 2. Sử dụng thành thạo và chính xác các kiểu dữ liệu kích thước cố định trong thư viện `<stdint.h>` (`uint8_t`, `uint16_t`, `uint32_t`, `int32_t`).
> 3. Phân biệt được sự khác nhau về vùng nhớ lưu trữ (Data/BSS, Stack, Heap) và vòng đời của biến toàn cục (Global), biến cục bộ (Local), và biến tĩnh (Static).
> 4. Giải thích sâu sắc 3 trường hợp bắt buộc phải sử dụng từ khóa `volatile` trong hệ thống nhúng (thao tác thanh ghi phần cứng, biến dùng chung trong ngắt ISR, và biến chia sẻ giữa các tác vụ RTOS).
> 5. Hiểu và áp dụng thành thạo kỹ thuật con trỏ ép kiểu hằng (`*(volatile uint32_t *)0x...`) để can thiệp trực tiếp vào ô nhớ phần cứng.
> 6. Giải thích nguyên lý ánh xạ cấu trúc `struct` chuẩn CMSIS (`GPIO_TypeDef`, `RCC_TypeDef`) kết hợp cơ chế căn chỉnh mảng đệm (Padding bytes) để khớp hoàn hảo với bản đồ địa chỉ thanh ghi trong RM0090.
> 7. Tính toán chính xác địa chỉ tuyệt đối của bất kỳ thanh ghi nào dựa trên công thức phân tầng: $\text{Địa chỉ thanh ghi} = \text{PERIPH-BASE} + \text{Bus-Offset} + \text{Peripheral-Offset} + \text{Register-Offset}$.
> 8. Làm chủ kỹ thuật thao tác bit (Bit-masking) bằng các toán tử logic `|`, `&`, `^`, `~`, `<<` để SET, CLEAR, TOGGLE và READ bit độc lập mà không ảnh hưởng đến các bit lân cận.
> 9. Thiết kế cấu trúc dự án nhúng đa file chuẩn công nghiệp: phân định rõ vai trò của file giao tiếp `.h` và file cài đặt `.c`, cơ chế chống nạp đệ quy Header Guard (`#ifndef`, `#define`, `#endif`) và từ khóa chia sẻ bộ nhớ `extern`.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc lõi Cortex-M4, các bus AHB1/APB, và Bản đồ bộ nhớ ngoại vi (Peripheral Memory Map).
> - Chương 2: Quản lý xung nhịp RCC và nguyên tắc cấp xung nhịp qua cơ chế Clock Gating trước khi thao tác ngoại vi.

---

## 3.1 Lập trình Bare-metal là gì

### 3.1.1 Khái niệm Bare-metal Programming

Trong công nghệ phần mềm nhúng, **Bare-metal Programming** (lập trình trực tiếp trên kim loại / phần cứng thuần túy) là phương pháp viết mã nguồn tương tác trực tiếp tới các thanh ghi vật lý của vi điều khiển mà **hoàn toàn không thông qua hệ điều hành (như FreeRTOS, Linux) hay các bộ thư viện bao bọc mức cao (như STM32Cube HAL)**.

<div align="center">

![So sánh kiến trúc phần mềm tiêu chuẩn và Bare-Metal](assets/ch02/fig_030.png)

*Hình 3.1 – So sánh kiến trúc phần mềm tiêu chuẩn (có OS / Middleware) và kiến trúc Bare-Metal.*

</div>

Khác với việc lập trình ứng dụng trên máy tính nơi lập trình viên được che chở bởi hệ điều hành, phương pháp Bare-metal mang lại những ưu thế và thách thức đặc thù:
- **Kiểm soát tuyệt đối phần cứng:** Lập trình viên biết chính xác từng chu kỳ máy CPU đang làm gì, dữ liệu được truyền qua bus nào, cờ trạng thái nào đang dựng lên trong thanh ghi.
- **Tối ưu hóa thời gian thực (Zero Overhead):** Loại bỏ hoàn toàn các lớp hàm bọc trung gian, các bước kiểm tra điều kiện rườm rà của thư viện. Mã máy sinh ra đạt tốc độ thực thi tối đa (1 chu kỳ xung nhịp) và dung lượng mã Flash/RAM nhỏ nhất.
- **Tính tất định (Deterministic Timing):** Thời gian đáp ứng của các sự kiện và ngắt hoàn toàn có thể tính toán chính xác đến từng nano-giây.

Về bản chất, vi điều khiển ARM Cortex-M4 quản lý toàn bộ các khối chức năng ngoại vi thông qua hệ thống các ô nhớ có địa chỉ vật lý xác định nằm trong bản đồ bộ nhớ phẳng (Unified Memory Map). Lập trình Bare-metal thực chất là **hành vi định vị tọa độ địa chỉ ô nhớ và can thiệp trực tiếp vào giá trị các bit của các thanh ghi chức năng (Special Function Registers - SFR)** bằng các công cụ toán học và cú pháp chuẩn của ngôn ngữ C.

---

### 3.1.2 Sự khác biệt bản chất giữa lập trình 8051 và STM32

Rất nhiều sinh viên khi chuyển từ các dòng vi điều khiển 8-bit truyền thống (như AT89S52 / 8051) sang dòng 32-bit STM32 thường gặp bỡ ngỡ trước sự phức tạp của mã nguồn. Bảng đối chiếu dưới đây làm sáng tỏ sự khác biệt về mặt kiến trúc phần cứng:

<div align="center">

![Kết nối giữa lõi ARM Cortex-M4 và Bus Matrix tới các khối ngoại vi](assets/ch02/fig_031.png)

*Hình 3.2 – Kết nối giữa lõi ARM Cortex-M4 và Bus Matrix tới các khối bộ nhớ và ngoại vi.*

</div>

| Tiêu chí so sánh | Vi điều khiển 8-bit cổ điển (8051) | Vi điều khiển 32-bit ARM Cortex-M4 (STM32F407) |
|---|---|---|
| **Không gian địa chỉ** | Phân mảnh: Vùng nhớ RAM nội, ROM nội và vùng thanh ghi SFR (`0x80`–`0xFF`) nằm ở các không gian địa chỉ riêng biệt. | **Không gian địa chỉ phẳng 4GB thống nhất (Memory-Mapped I/O):** Mọi thanh ghi ngoại vi nằm chung trên bản đồ bộ nhớ tuyến tính 32-bit. |
| **Định vị thanh ghi** | Hỗ trợ định vị từng bit trực tiếp phần cứng (Bit-addressable). Lệnh ghi Port rất ngắn gọn: `P0 = 0xFF;`. | **Tổ chức theo cụm cấu trúc (Struct 32-bit):** Mỗi cổng GPIO gồm 10 thanh ghi 32-bit (`MODER`, `ODR`, `BSRR`...) quản lý đa tính năng. Truy xuất qua con trỏ: `GPIOA->ODR = 0xFFFF;`. |
| **Hạ tầng Bus** | Đơn bus: CPU nối trực tiếp vào các chân Port mà không qua bộ điều phối trung gian. | **Ma trận Bus đa tầng (Multi-layer Bus Matrix):** Tín hiệu từ CPU phải đi qua Bus Matrix, cầu nối AHB1/APB để đến thanh ghi ngoại vi. |
| **Quản lý năng lượng** | Ngoại vi luôn được cấp nguồn và hoạt động ngay khi chip có điện. | **Cơ chế Clock Gating nghiêm ngặt:** Sau Reset, toàn bộ ngoại vi bị ngắt xung nhịp. Bắt buộc phải bật xung qua `RCC->AHB1ENR` trước khi ghi thanh ghi. |

---

## 3.2 Kiểu dữ liệu chuẩn `<stdint.h>`

Trong ngôn ngữ lập trình C truyền thống (chuẩn C89), kích thước của các kiểu dữ liệu nguyên thủy (như `int`, `short`, `long`) **hoàn toàn không được cố định**, mà phụ thuộc vào kiến trúc của bộ vi xử lý và trình biên dịch (Compiler):
- Trên vi điều khiển 8-bit (như Arduino Uno / ATmega328P): kiểu `int` chỉ chiếm **16-bit (2 bytes)**.
- Trên vi điều khiển 32-bit (STM32F407) hoặc máy tính x86: kiểu `int` chiếm **32-bit (4 bytes)**.

Trong lập trình hệ thống nhúng, mọi thanh ghi phần cứng đều có độ rộng vật lý cố định (8-bit, 16-bit, hoặc 32-bit). Nếu sử dụng các kiểu dữ liệu không rõ ràng như `unsigned int`, khi chuyển mã nguồn giữa các nền tảng khác nhau, chương trình sẽ lập tức bị sai lệch kích thước thanh ghi, dẫn đến ghi đè sang các ô nhớ lân cận và gây sập hệ thống.

Để giải quyết triệt để sự thiếu nhất quán này, chuẩn quốc tế C99 (ISO/IEC 9899:1999) ban hành thư viện tiêu đề tiêu chuẩn `<stdint.h>`, định nghĩa các kiểu dữ liệu số nguyên có độ rộng bit cố định và tường minh:

| Kiểu dữ liệu C truyền thống | Kiểu chuẩn `<stdint.h>` | Kích thước | Dấu | Dải giá trị biểu diễn | Ứng dụng tiêu biểu trong STM32 |
|---|:---:|:---:|:---:|:---:|---|
| `unsigned char` | `uint8_t` | 8 bits (1 byte) | Không dấu | $0$ đến $255$ | Đệm dữ liệu UART, mã ASCII, thanh ghi 8-bit. |
| `signed char` | `int8_t` | 8 bits (1 byte) | Có dấu | $-128$ đến $+127$ | Dữ liệu cảm biến nhiệt độ dải hẹp. |
| `unsigned short` | `uint16_t` | 16 bits (2 bytes) | Không dấu | $0$ đến $65{,}535$ | Giá trị bộ đếm Timer 16-bit (`TIMx->CNT`, `ARR`), thanh ghi Flash. |
| `signed short` | `int16_t` | 16 bits (2 bytes) | Có dấu | $-32{,}768$ đến $+32{,}767$ | Dữ liệu cảm biến gia tốc, con quay hồi chuyển (MPU6050). |
| `unsigned int` | `uint32_t` | 32 bits (4 bytes) | Không dấu | $0$ đến $4{,}294{,}967{,}295$ | Thanh ghi cấu hình ngoại vi 32-bit của STM32, địa chỉ con trỏ ô nhớ. |
| `signed int` | `int32_t` | 32 bits (4 bytes) | Có dấu | $-2{,}147{,}483{,}648$ đến $+2{,}147{,}483{,}647$ | Kết quả tính toán bộ lọc số DSP, biến tích phân PID. |
| `unsigned long long` | `uint64_t` | 64 bits (8 bytes) | Không dấu | $0$ đến $\approx 1.84 \times 10^{19}$ | Biến đếm thời gian hệ thống thời gian thực (Microsecond Tick Counter). |

> [!TIP] **Quy ước vàng:**
> Trong toàn bộ giáo trình và các bài Lab, tuyệt đối không dùng các kiểu `int`, `short`, `long` trần trụi. Mọi khai báo biến và thanh ghi đều bắt buộc sử dụng chuẩn `<stdint.h>` (ví dụ: `uint32_t`, `uint16_t`, `uint8_t`).

---

## 3.3 Phân loại biến và Phân vùng bộ nhớ (Global, Local, Static)

Việc khai báo biến trong C không chỉ quyết định phạm vi truy cập (Scope) của phần mềm, mà còn quyết định trực tiếp vị trí ô nhớ vật lý trên chip RAM/Flash (Hardware Memory Segment):

```
             BẢN ĐỒ PHÂN BỔ BỘ NHỚ BIẾN TRÊN STM32F4
┌─────────────────────────────────────────────────────────────┐
│ VÙNG FLASH (Non-volatile):                                  │
│  - Mã lệnh thực thi: Đoạn .text                             │
│  - Hằng số bất biến: Đoạn .rodata (const uint32_t ...)      │
├─────────────────────────────────────────────────────────────┤
│ VÙNG SRAM (Volatile):                                       │
│  - Biến toàn cục / static có khởi tạo: Đoạn .data           │
│  - Biến toàn cục / static chưa khởi tạo: Đoạn .bss          │
│  - Bộ nhớ cấp phát động (malloc): Vùng HEAP (phát triển lên)│
│  - Biến cục bộ hàm / Ngăn xếp ngắt: Vùng STACK (phát triển xuống) │
└─────────────────────────────────────────────────────────────┘
```

### 3.3.1 Biến toàn cục (Global Variable)
- **Đặc tính:** Được khai báo bên ngoài tất cả các hàm. Có phạm vi truy cập trên toàn bộ chương trình (hoặc chia sẻ qua nhiều file bằng từ khóa `extern`).
- **Vị trí bộ nhớ:** Được cấp phát cố định trong vùng RAM Data Segment (`.data` nếu có khởi tạo giá trị khác 0, hoặc `.bss` nếu chưa khởi tạo). Tồn tại vĩnh viễn suốt vòng đời hoạt động của vi điều khiển.
- **Hạn chế:** Tiêu tốn RAM vĩnh viễn, dễ bị xung đột dữ liệu ngoài ý muốn nếu nhiều hàm hoặc ngắt cùng ghi đè.

### 3.3.2 Biến cục bộ (Local Variable)
- **Đặc tính:** Khai báo bên trong thân hàm hoặc khối lệnh `{ }`. Chỉ có giá trị sử dụng trong phạm vi hàm đó.
- **Vị trí bộ nhớ:** Được cấp phát động trên Ngăn xếp Stack. Khi hàm được gọi, con trỏ ngăn xếp dịch chuyển để tạo ô nhớ cho biến; khi hàm kết thúc (lệnh `return`), vùng nhớ này tự động bị giải phóng.
- **Ưu điểm:** Tiết kiệm RAM tối đa. Không lưu lại giá trị giữa các lần gọi hàm kế tiếp.

### 3.3.3 Biến tĩnh (Static Variable)
- **Cú pháp:** `static uint32_t counter = 0;`
- **Bản chất:** Biến static trong hàm là sự kết hợp độc đáo: nó có **phạm vi truy cập cục bộ** (chỉ hàm khai báo mới được dùng, tránh bị can thiệp từ ngoài) nhưng lại có **thời gian tồn tại vĩnh viễn** như biến toàn cục (lưu tại Data Segment). Nó chỉ khởi tạo duy nhất 1 lần khi khởi động chip và **lưu giữ nguyên vẹn giá trị** giữa các lần gọi hàm kế tiếp.

---

## 3.4 Từ khóa volatile

Trong lập trình hệ thống nhúng, **`volatile` là từ khóa quan trọng bậc nhất**. Đây là một chỉ thị nghiêm ngặt gửi tới trình biên dịch (Compiler): *"Giá trị của biến này có thể bị thay đổi bất cứ lúc nào bởi một tác nhân bên ngoài phần cứng hoặc luồng ngắt; do đó trình biên dịch KHÔNG ĐƯỢC PHÉP áp dụng bất kỳ biện pháp tối ưu hóa thanh ghi (Cache Optimization) nào lên biến này, mà bắt buộc phải đọc/ghi trực tiếp vào ô nhớ RAM thật trong mỗi lần thực thi."*

### 3.4.1 Phân tích lỗi tối ưu hóa thường gặp (Vòng lặp vô hạn do thiếu volatile)

Xét đoạn mã chờ cờ sự kiện nút nhấn chuyển trạng thái:

```c
// TRƯỜNG HỢP 1: KHÔNG DÙNG volatile (Nguy cơ lỗi treo hệ thống)
uint8_t flag = 0;

void Wait_For_Button(void) {
    while (flag == 0) {
        // Chờ hàm ngắt EXTI nhảy vào đặt flag = 1
    }
}
```

- **Cách trình biên dịch tối ưu hóa:** Khi bật mức tối ưu hóa cao (`-O2` hoặc `-O3`), Compiler phân tích thấy bên trong thân vòng lặp `while` hoàn toàn không có câu lệnh nào làm thay đổi biến `flag`. Để tối ưu tốc độ, trình biên dịch sinh mã hợp ngữ nạp giá trị của `flag` từ RAM vào thanh ghi CPU (ví dụ thanh ghi `R0`) **đúng một lần duy nhất**, sau đó vòng lặp chỉ kiểm tra thanh ghi `R0`:
  ```assembly
  LDR   R0, [flag]      ; Đọc biến flag từ RAM vào R0 một lần duy nhất
  LOOP:
  CMP   R0, #0          ; So sánh R0 với 0
  BEQ   LOOP            ; Nếu bằng 0, nhảy quẩn tại chỗ (Vòng lặp vô hạn!)
  ```
  Hệ quả: Ngay cả khi nút bấm được nhấn và hàm ngắt đã nhảy vào ghi `flag = 1` trong ô nhớ RAM, CPU vẫn mải miết kiểm tra thanh ghi `R0` (vẫn đang lưu giá trị cũ là 0). Chương trình bị **treo vĩnh viễn trong vòng lặp vô hạn!**

- **Khi có từ khóa `volatile`:**
  ```c
  // TRƯỜNG HỢP 2: CÓ TỪ KHÓA volatile (Chuẩn mực hệ thống nhúng)
  volatile uint8_t flag = 0;
  ```
  Trình biên dịch bị cấm tối ưu hóa, buộc phải sinh mã hợp ngữ đọc lại ô nhớ RAM trong từng chu kỳ lặp:
  ```assembly
  LOOP:
  LDRB  R0, [flag]      ; BẮT BUỘC đọc lại giá trị mới nhất từ ô nhớ RAM
  CMP   R0, #0
  BEQ   LOOP            ; Thoát vòng lặp ngay khi RAM thay đổi thành 1
  ```

### 3.4.2 Ba trường hợp bắt buộc phải sử dụng volatile trong hệ thống nhúng
1. **Thao tác với các thanh ghi ngoại vi (Memory-Mapped I/O Registers):** Giá trị trong các thanh ghi như `GPIOA->IDR`, `USART1->SR`, `ADC1->DR` liên tục biến đổi theo trạng thái điện áp thực tế bên ngoài chip mà phần mềm không kiểm soát được.
2. **Biến toàn cục dùng chung giữa hàm ngắt (ISR) và luồng chính (`main`):** Hàm ngắt xảy ra bất đồng bộ và cắt ngang luồng tuần hoàn của hàm `main()`.
3. **Biến chia sẻ giữa nhiều tác vụ trong Hệ điều hành thời gian thực (RTOS Tasks).**

> [!WARNING] **Giới hạn của `volatile` — Không đảm bảo tính nguyên tử (Atomicity):**
> Từ khóa `volatile` chỉ ngăn trình biên dịch tối ưu hóa (cache vào thanh ghi CPU hoặc loại bỏ lệnh đọc/ghi thừa). `volatile` **không** biến phép toán đọc–sửa–ghi (như `counter++` hay `GPIOA->ODR |= mask`) thành thao tác nguyên tử và **không** thay thế được cơ chế đồng bộ hóa. Khi nhiều luồng hoặc ngắt cùng sửa một biến/thanh ghi, vẫn cần thanh ghi ghi đơn nguyên tử (như `GPIOA->BSRR`), đoạn găng khóa ngắt tạm thời (`__disable_irq()` / `__enable_irq()`), hoặc Mutex trong RTOS.

---

## 3.5 Con trỏ và truy cập thanh ghi phần cứng

Con trỏ (Pointer) là biến đặc biệt dùng để lưu trữ địa chỉ của một ô nhớ khác trong không gian bộ nhớ 4 GB của vi điều khiển. Trong lập trình Bare-metal, con trỏ là cầu nối trực tiếp cho phép mã nguồn C đọc và ghi xuống từng thanh ghi vật lý của chip mà không cần đến bất kỳ lớp hệ điều hành trung gian nào.

### 3.5.1 Truy cập bộ nhớ bằng con trỏ

<div align="center">

![Nguyên lý biến con trỏ trong bộ nhớ SRAM, phép gán và truyền con trỏ vào hàm](assets/ch03/fig_03_3_pointer_memory_basics.png)

*Hình 3.3 – Nguyên lý biến con trỏ trên bộ nhớ SRAM của STM32F407 (A), phân biệt hai phép gán `*ptr = ...` và `ptr = ...` (B), và cơ chế truyền con trỏ vào hàm để tác động trực tiếp lên ô nhớ gốc (C).*

</div>

Quan sát phần A của Hình 3.3, mỗi biến khai báo trong C đều được cấp phát tại một địa chỉ xác định trên SRAM (vùng `0x2000 0000` trở đi trên STM32F407): giả sử để minh họa, biến `x` nằm tại `0x2000 0004` lưu giá trị `10`, biến `y` nằm tại `0x2000 0008` lưu giá trị `99`. *(Lưu ý: Các địa chỉ `0x2000 0004`, `0x2000 0008`, `0x2000 000C` trong hình và đoạn mã chỉ là **địa chỉ minh họa**; trên thực tế, biến cục bộ trong hàm được trình biên dịch đặt trên vùng Stack hoặc giữ tạm trực tiếp trong thanh ghi lõi `R0–R3` của CPU.)* Khác với biến thường, biến con trỏ được khai báo theo cú pháp `kiểu_dữ_liệu *tên_con_trỏ;` (ví dụ `uint32_t *ptr = &x;`) dùng để lưu **địa chỉ** của ô nhớ đích chứ không lưu giá trị dữ liệu trực tiếp: ô nhớ `0x2000 000C` của `ptr` chứa con số `0x2000 0004` chính là địa chỉ lấy từ toán tử `&x`. Trên kiến trúc ARM Cortex-M4 32-bit, bản thân mọi biến con trỏ đều chiếm đúng **4 byte** để chứa đủ địa chỉ 32-bit; còn kiểu dữ liệu khai báo kèm theo (`uint8_t *`, `uint16_t *`, `uint32_t *`) quy định độ rộng dữ liệu mỗi lần CPU truy xuất ô nhớ đích (với thanh ghi STM32F407 rộng 32 bit, ta dùng `uint32_t *`).

Khi thao tác với con trỏ, ta cần phân biệt rạch ròi ba biểu thức `ptr`, `&ptr` và `*ptr`, cũng như hai dạng phép gán minh họa ở phần B của Hình 3.3. Biểu thức `ptr` trả về địa chỉ đang được lưu bên trong con trỏ (`0x2000 0004`); `&ptr` là địa chỉ riêng của chính biến con trỏ (`0x2000 000C`); còn toán tử giải tham chiếu `*ptr` cho phép đọc hoặc ghi thẳng vào nội dung ô nhớ mà `ptr` đang trỏ tới. Do đó, phép gán **`*ptr = 25;`** giữ nguyên hướng trỏ của `ptr` nhưng ghi đè giá trị `25` xuống ô nhớ `0x2000 0004`, khiến biến `x` lập tức đổi từ `10` thành `25`. Ngược lại, phép gán **`ptr = &y;`** (hoặc gán hai con trỏ cùng kiểu `p2 = ptr;`) chỉ thay đổi địa chỉ lưu trong biến con trỏ để trỏ sang ô nhớ mới (`0x2000 0008`), hoàn toàn không làm thay đổi dữ liệu cũ của `x`.

Đặc điểm cốt lõi nhất của con trỏ trong lập trình nhúng nằm ở kỹ thuật **truyền con trỏ vào hàm (Pass-by-Pointer)** ở phần C của Hình 3.3. Nếu ta truyền một biến hoặc giá trị thanh ghi theo kiểu tham trị (`void Set_Bit(uint32_t r)`), hàm chỉ nhận một bản sao tạm trên Stack nên mọi thay đổi lên `r` đều bị hủy khi thoát hàm, không làm đổi ô nhớ gốc. Trái lại, khi truyền **địa chỉ** qua tham số con trỏ (`void Set_Bit(volatile uint32_t *reg, uint8_t bit)`), câu lệnh giải tham chiếu `*reg |= (1U << bit);` bên trong hàm sẽ ghi xuyên qua địa chỉ thực xuống đúng ô nhớ gốc. Nhờ kiến trúc Memory-Mapped I/O của STM32F407, chỉ cần địa chỉ truyền vào là địa chỉ của một thanh ghi ngoại vi, mọi thao tác thay đổi nội dung con trỏ (`*reg = ...`) sẽ lập tức làm trạng thái mạch phần cứng thay đổi theo:

```c
/* Hàm dùng chung đặt 1 bit lên mức 1 thông qua con trỏ */
void Set_Bit(volatile uint32_t *reg, uint8_t bit) {
    *reg |= (1U << bit);   /* Ghi trực tiếp vào ô nhớ/thanh ghi mà reg đang trỏ tới */
}

void Pointer_Demo(void) {
    uint32_t x = 10, y = 99;
    uint32_t *ptr = &x;    /* Khai báo con trỏ và gán địa chỉ biến x (0x2000 0004) */

    *ptr = 25;             /* Đổi NỘI DUNG tại địa chỉ đích -> x đổi thành 25 */
    ptr  = &y;             /* Đổi HƯỚNG TRỎ sang y (0x2000 0008) -> x vẫn là 25 */

    /* Truyền địa chỉ biến (hoặc địa chỉ thanh ghi) vào hàm để sửa trực tiếp ô nhớ gốc */
    volatile uint32_t sim_reg = 0;
    Set_Bit(&sim_reg, 6);  /* sim_reg đổi trực tiếp thành 0x0000 0040 (bit 6 = 1) */
}
```

### 3.5.2 Kỹ thuật ép kiểu địa chỉ tuyệt đối thành con trỏ phần cứng

<div align="center">

![Từ hằng số địa chỉ đến điều khiển chân phần cứng bằng con trỏ ép kiểu](assets/ch03/fig_03_4_pointer_to_hardware_reg.png)

*Hình 3.4 – Quy trình 4 bước chuyển hằng số địa chỉ `0x4002 0014` thành con trỏ `volatile uint32_t *` để ghi trực tiếp xuống thanh ghi `GPIOA_ODR` và làm thay đổi mức điện áp trên chân `PA6`.*

</div>

Khi đã nắm cơ chế truy cập ô nhớ bằng con trỏ ở Mục 3.5.1, ta áp dụng trực tiếp lên thanh ghi phần cứng của STM32F407. Khác với biến nằm trên SRAM có thể lấy địa chỉ bằng toán tử `&x`, các thanh ghi ngoại vi đã được nhà sản xuất cố định tại các địa chỉ tuyệt đối trong bản đồ bộ nhớ RM0090 — ví dụ thanh ghi xuất dữ liệu `GPIOA_ODR` nằm cố định tại `0x4002 0014`. Vì con số `0x40020014UL` ban đầu chỉ là một hằng số nguyên 32-bit, ta cần ép kiểu nó thành con trỏ `volatile uint32_t *` (kèm từ khóa `volatile` để cấm trình biên dịch tối ưu hóa bỏ qua thao tác phần cứng), sau đó dùng toán tử giải tham chiếu `*` hoặc truyền con trỏ đó vào hàm `Set_Bit()` như trên Hình 3.4:

```c
/* Cách 1: Khai báo con trỏ trỏ thẳng vào địa chỉ thanh ghi GPIOA_ODR (0x4002 0014) */
volatile uint32_t *pGPIOA_ODR = (volatile uint32_t *) 0x40020014UL;

*pGPIOA_ODR |= (1U << 6);      /* Ghi bit 6 = 1 vào GPIOA_ODR -> chân PA6 lên 3,3 V */
Set_Bit(pGPIOA_ODR, 6);        /* Hoặc truyền con trỏ thanh ghi vào hàm điều khiển dùng chung */

/* Cách 2: Đóng gói phép ép kiểu và giải tham chiếu thành Macro gọn nhẹ */
#define MY_GPIOA_ODR    (*((volatile uint32_t *) 0x40020014UL))

MY_GPIOA_ODR |= (1U << 6);     /* Xuất mức HIGH (3,3 V) ra chân PA6 */
MY_GPIOA_ODR &= ~(1U << 6);    /* Kéo mức LOW (0 V) trên chân PA6 */
```

Ở cả hai cách viết trên, khi CPU thực thi phép ghi vào nội dung mà con trỏ trỏ tới (`*pGPIOA_ODR` hay `MY_GPIOA_ODR`), lệnh ghi `STR` đi qua bus AHB1 tới đúng ô địa chỉ `0x4002 0014`, làm lật flip-flop bit 6 của thanh ghi `GPIOA_ODR` và thay đổi ngay điện áp trên chân vật lý `PA6`. Kỹ thuật ép kiểu địa chỉ này hoàn toàn chính xác, nhưng khi cần quản lý hàng trăm thanh ghi khác nhau, ta sẽ kết hợp con trỏ với cấu trúc `struct` theo chuẩn CMSIS ở Mục 3.6 để mã nguồn gọn và an toàn hơn.

---

## 3.6 Ánh xạ thanh ghi bằng struct theo chuẩn CMSIS-Device

Nếu một vi điều khiển có hàng trăm thanh ghi, việc dùng `#define` cho từng địa chỉ riêng lẻ sẽ làm mã nguồn khó kiểm soát và dễ sai lệch địa chỉ. Chuẩn **ARM CMSIS** giải quyết vấn đề này bằng cách kết hợp **cấu trúc dữ liệu `struct`** và **phép ép kiểu con trỏ**.

> [!IMPORTANT] **Phân biệt CMSIS-Core, CMSIS-Device và Thư viện HAL:**
> - **Bare-metal** là phương pháp lập trình thao tác trực tiếp thanh ghi, không phải tên một bộ thư viện.
> - **CMSIS-Core** (`core_cm4.h`) do ARM cung cấp: định nghĩa các cấu trúc thanh ghi lõi Cortex-M4 như `SysTick`, `NVIC`, `SCB`.
> - **CMSIS-Device** (`stm32f407xx.h`, gọi qua `#include "stm32f4xx.h"`) do ST cung cấp: định nghĩa sẵn các cấu trúc thanh ghi ngoại vi (`GPIO_TypeDef`, `RCC_TypeDef`, `TIM_TypeDef`...) và con trỏ gốc (`GPIOA`, `RCC`, `TIM2`...). Khi dùng CMSIS-Device, người học **vẫn đang lập trình Bare-metal trực tiếp trên thanh ghi** với tên gọi chuẩn hóa.
> - **HAL** (`stm32f4xx_hal.h`) mới là thư viện trừu tượng hóa phần cứng cung cấp các hàm API cấp cao (`HAL_GPIO_Init`, `HAL_GPIO_WritePin`...) được xây dựng đè lên CMSIS-Device.
>
> Trong các đoạn mã minh họa cơ chế bên dưới, ta cố ý đặt tiền tố **`MY_`** (`MY_GPIO_TypeDef`, `MY_GPIOA`, `MY_RCC_TypeDef`, `MY_RCC`) để không xung đột tên với `stm32f407xx.h` nếu biên dịch trong cùng một dự án. Trong dự án thực tế, chỉ cần `#include "stm32f4xx.h"` và dùng trực tiếp `GPIOA`, `RCC` có sẵn.

### 3.6.1 Nguyên lý hình học của Struct trong bộ nhớ

Trong ngôn ngữ C, các thành viên khai báo bên trong một `struct` được trình biên dịch bố trí **liên tiếp nhau trong bộ nhớ** theo đúng thứ tự từ trên xuống dưới. Theo tài liệu **RM0090 (GPIO register map)**, 10 thanh ghi điều khiển của một cổng GPIO (ví dụ `GPIOA` bắt đầu tại địa chỉ cơ sở `0x4002 0000`) đều có độ rộng 32 bit và nằm liền kề nhau, cách đều đúng **4 byte** (`0x00`, `0x04`, `0x08`, ..., `0x24`), như minh họa trên Hình 3.5:

<div align="center">

![Ánh xạ cấu trúc GPIO_TypeDef lên không gian địa chỉ thanh ghi GPIOA](assets/ch03/fig_03_5_gpio_struct_memory_map.png)

*Hình 3.5 – Ánh xạ từng thành viên của cấu trúc `GPIO_TypeDef` (kích thước 4 byte/thành viên) lên không gian địa chỉ thanh ghi phần cứng của `GPIOA` (`0x4002 0000` – `0x4002 0024`) theo RM0090.*

</div>

Quan sát Hình 3.5, để ghi cấu hình vào thanh ghi `GPIOA_MODER` (tại địa chỉ `0x4002 0000`) hay xuất mức logic ra thanh ghi `GPIOA_ODR` (tại địa chỉ `0x4002 0014`), ta hoàn toàn có thể thao tác trực tiếp thông qua địa chỉ tuyệt đối bằng con trỏ ép kiểu, chẳng hạn `*(volatile uint32_t *)0x40020014`. Tuy nhiên, cách làm này rất bất tiện trong thực tế: một vi điều khiển STM32F407 có hàng trăm thanh ghi trải khắp nhiều ngoại vi, việc phải ghi nhớ và khai báo rời rạc từng địa chỉ cụ thể khiến mã nguồn dài dòng, khó bảo trì và rất dễ nhầm lẫn.

Vì các thanh ghi của `GPIOA` đều rộng 32 bit (`uint32_t`, 4 byte) và xếp liền kề nhau theo độ lệch (`Offset`) tăng đều từng bước `+0x04`, ta có thể mô phỏng cách CMSIS-Device gom trọn khối thanh ghi đó vào một cấu trúc dữ liệu (đặt tên minh họa là `MY_GPIO_TypeDef`, giữ đúng thứ tự theo RM0090, dùng `volatile` để CPU luôn truy xuất trực tiếp phần cứng, và gom hai thanh ghi kề nhau `AFRL`/`AFRH` thành mảng `AFR[2]`). Khi đó, ta chỉ cần nhớ **duy nhất địa chỉ cơ sở** `0x4002 0000` của cổng `GPIOA` và ép kiểu địa chỉ này thành con trỏ cấu trúc `MY_GPIO_TypeDef *`:

```c
/* Mô phỏng cấu trúc 10 thanh ghi liên tiếp của một cổng GPIO (dùng tiền tố MY_ tránh trùng CMSIS) */
typedef struct {
    volatile uint32_t MODER;    /* Offset: 0x00 (Thanh ghi chế độ) */
    volatile uint32_t OTYPER;   /* Offset: 0x04 (Thanh ghi kiểu ngõ ra) */
    volatile uint32_t OSPEEDR;  /* Offset: 0x08 (Thanh ghi tốc độ) */
    volatile uint32_t PUPDR;    /* Offset: 0x0C (Thanh ghi trở kéo) */
    volatile uint32_t IDR;      /* Offset: 0x10 (Thanh ghi đọc dữ liệu vào) */
    volatile uint32_t ODR;      /* Offset: 0x14 (Thanh ghi xuất dữ liệu ra) */
    volatile uint32_t BSRR;     /* Offset: 0x18 (Thanh ghi đặt/xóa bit nguyên tử) */
    volatile uint32_t LCKR;     /* Offset: 0x1C (Thanh ghi khóa cấu hình) */
    volatile uint32_t AFR[2];   /* Offset: 0x20 - 0x24 (AFRL và AFRH) */
} MY_GPIO_TypeDef;

#define MY_GPIOA  ((MY_GPIO_TypeDef *) 0x40020000UL)

/* Ví dụ ghi thanh ghi ODR (xuất mức 1 ra chân PA6) và đọc thanh ghi IDR */
MY_GPIOA->ODR |= (1U << 6);          /* Trình biên dịch tự tính: 0x40020000 + 0x14 = 0x40020014 */
uint32_t pin_state = MY_GPIOA->IDR;  /* Trình biên dịch tự tính: 0x40020000 + 0x10 = 0x40020010 */

/* Trong dự án thực tế khi đã #include "stm32f4xx.h", dùng trực tiếp định nghĩa chuẩn CMSIS-Device:
 * GPIOA->ODR |= (1U << 6);
 * uint32_t pin_state = GPIOA->IDR;
 */
```

Trong hai câu lệnh minh họa trên, khi ta viết `MY_GPIOA->ODR |= (1U << 6);` (hoặc `GPIOA->ODR |= (1U << 6);` theo CMSIS-Device), trình biên dịch dựa vào thứ tự thành viên trong cấu trúc (5 thành viên `uint32_t` đứng trước, tương ứng `5 × 4 = 20 = 0x14` byte) để tự động cộng địa chỉ cơ sở với độ lệch thành `0x4002 0014` (dòng tô vàng trên Hình 3.5) rồi ghi giá trị trực tiếp xuống thanh ghi phần cứng `GPIOA_ODR`. Tương tự, phép đọc `GPIOA->IDR` tự động trỏ đúng về địa chỉ `0x4002 0010` để lấy trạng thái logic hiện tại trên các chân của cổng `GPIOA`. Nhờ cách tổ chức này, toàn bộ các cổng khác như `GPIOB`, `GPIOC`,... trong `stm32f407xx.h` cũng chỉ cần tái sử dụng đúng một cấu trúc `GPIO_TypeDef` duy nhất với địa chỉ cơ sở tương ứng của từng cổng.

### 3.6.2 Kỹ thuật mảng đệm (Padding bytes)

Không phải mọi khối ngoại vi đều có các thanh ghi xếp khít liên tục như GPIO. Trên thực tế, khi tra cứu bản đồ thanh ghi khối **RCC** trong tài liệu **RM0090** (bắt đầu từ `RCC_BASE = 0x4002 3800`), giữa các thanh ghi chức năng xuất hiện những khoảng trống không sử dụng gọi là vùng **Reserved**, như minh họa trên Hình 3.6:

<div align="center">

![Vai trò mảng đệm Padding trong cấu trúc RCC_TypeDef](assets/ch03/fig_03_6_rcc_padding_memory_map.png)

*Hình 3.6 – Bản đồ bộ nhớ khối RCC (`0x4002 3800` – `0x4002 3830`) minh họa vai trò của vùng đệm `RESERVED0` và `RESERVED1[2]` để căn chỉnh đúng địa chỉ thanh ghi `RCC_AHB1ENR` (`+0x30`).*

</div>

Quan sát Hình 3.6, thanh ghi `RCC_AHB3RSTR` nằm ở độ lệch `+0x18`, nhưng thanh ghi kế tiếp `RCC_APB1RSTR` lại nằm ở `+0x20` (bỏ trống 4 byte tại `+0x1C`); tương tự, sau `RCC_APB2RSTR` (`+0x24`) có khoảng trống 8 byte (`+0x28` và `+0x2C`) trước khi đến thanh ghi `RCC_AHB1ENR` (`+0x30`). Để đọc hoặc ghi vào `RCC_AHB1ENR`, ta vẫn có thể dùng địa chỉ tuyệt đối `0x4002 3830`, nhưng nếu muốn tận dụng sự tiện lợi của cấu trúc `RCC_TypeDef` mà chỉ khai báo các thanh ghi có thật, trình biên dịch sẽ xếp chúng liên tiếp nhau và đẩy `AHB1ENR` trượt sai về `+0x24` (`0x4002 3824`), khiến lệnh bật clock vô tình ghi đè sang `RCC_APB2RSTR`.

Để khắc phục hoàn toàn lỗi lệch địa chỉ này, ta chèn thêm các biến hoặc mảng đệm (Padding) đúng bằng kích thước vùng trống phần cứng — cụ thể là `uint32_t RESERVED0` (lấp 4 byte tại `+0x1C`) và `uint32_t RESERVED1[2]` (lấp 8 byte tại `+0x28` – `+0x2C`), đồng thời có thể dùng `_Static_assert` kết hợp `offsetof()` của chuẩn C11 để trình biên dịch tự kiểm tra độ lệch ngay lúc biên dịch:

```c
#include <stddef.h>
#include <stdint.h>

/* Mô phỏng cấu trúc RCC có mảng đệm Padding (dùng tiền tố MY_ tránh trùng stm32f407xx.h) */
typedef struct {
    volatile uint32_t CR;            /* Offset: 0x00 */
    volatile uint32_t PLLCFGR;       /* Offset: 0x04 */
    volatile uint32_t CFGR;          /* Offset: 0x08 */
    volatile uint32_t CIR;           /* Offset: 0x0C */
    volatile uint32_t AHB1RSTR;      /* Offset: 0x10 */
    volatile uint32_t AHB2RSTR;      /* Offset: 0x14 */
    volatile uint32_t AHB3RSTR;      /* Offset: 0x18 */
    uint32_t RESERVED0;              /* Offset: 0x1C (Đệm 4 byte lấp vùng trống) */
    volatile uint32_t APB1RSTR;      /* Offset: 0x20 */
    volatile uint32_t APB2RSTR;      /* Offset: 0x24 */
    uint32_t RESERVED1[2];           /* Offset: 0x28 - 0x2C (Đệm 8 byte lấp vùng trống) */
    volatile uint32_t AHB1ENR;       /* Offset: 0x30 (Khớp chính xác 0x4002 3830) */
} MY_RCC_TypeDef;

/* Kiểm tra căn chỉnh ngay lúc biên dịch (C11): báo lỗi ngay nếu thiếu hoặc thừa byte đệm */
_Static_assert(offsetof(MY_RCC_TypeDef, AHB1ENR) == 0x30U, "Sai offset thanh ghi AHB1ENR!");

#define MY_RCC  ((MY_RCC_TypeDef *) 0x40023800UL)

/* Ví dụ ghi thanh ghi AHB1ENR (bật xung nhịp GPIOA) và đọc cờ ổn định HSE trong CR */
MY_RCC->AHB1ENR |= (1U << 0);                   /* Ghi đúng vào 0x4002 3800 + 0x30 = 0x4002 3830 */
uint32_t hse_ready = (MY_RCC->CR & (1U << 17)); /* Đọc bit HSERDY tại 0x4002 3800 + 0x00 */

/* Trong dự án thực tế khi đã #include "stm32f4xx.h", dùng trực tiếp: RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN; */
```

Nhờ hai trường đệm `RESERVED0` và `RESERVED1[2]`, tổng độ lệch các thành viên đứng trước `AHB1ENR` đạt đúng `12 × 4 = 48 = 0x30` byte (được xác nhận tĩnh bởi `_Static_assert`), bảo đảm CPU ghi chính xác vào thanh ghi vật lý `0x4002 3830` (dòng tô vàng trên Hình 3.6) mà không ảnh hưởng tới các thanh ghi lân cận.

### 3.6.3 Ánh xạ địa chỉ gốc và cú pháp toán tử mũi tên `->`

Khi đã có khung cấu trúc dữ liệu (`GPIO_TypeDef`, `RCC_TypeDef` trong tệp chuẩn `stm32f407xx.h` của CMSIS-Device), bước cuối cùng là gắn khung cấu trúc đó vào đúng địa chỉ cơ sở phần cứng thông qua phép ép kiểu con trỏ và truy xuất từng thanh ghi bằng toán tử mũi tên (`->`), theo luồng giải mã minh họa trên Hình 3.7:

<div align="center">

![Cơ chế giải mã địa chỉ của toán tử mũi tên trong CMSIS](assets/ch03/fig_03_7_pointer_arrow_decode.png)

*Hình 3.7 – Cơ chế giải mã địa chỉ của toán tử mũi tên (`->`) từ mã nguồn C chuẩn CMSIS xuống lệnh đọc/ghi thanh ghi phần cứng qua bus AHB1.*

</div>

Thay vì tự cộng tay từng địa chỉ vật lý mỗi lần đọc hoặc ghi một thanh ghi mới, tệp `stm32f407xx.h` định nghĩa địa chỉ cơ sở của ngoại vi một lần duy nhất (`GPIOA_BASE = 0x40020000UL`) rồi ép kiểu thành con trỏ cấu trúc `((GPIO_TypeDef *) GPIOA_BASE)`. Khi chương trình dùng cú pháp mũi tên `->`, toàn bộ phép tính địa chỉ được trình biên dịch xử lý ngay tại thời điểm biên dịch:

```c
/* Trích nguyên lý định nghĩa chuẩn bên trong tệp stm32f407xx.h (CMSIS-Device) — không tự khai báo lại: */
// #define GPIOA_BASE  (0x40020000UL)
// #define GPIOA       ((GPIO_TypeDef *) GPIOA_BASE)

/* Thao tác ghi và đọc trực tiếp trong mã nguồn dự án (sau khi #include "stm32f4xx.h"): */
GPIOA->ODR |= (1U << 6);            /* Ghi bit 6 vào GPIOA_ODR (0x4002 0014) */
uint32_t input_val = GPIOA->IDR;    /* Đọc trạng thái 16 chân từ GPIOA_IDR (0x4002 0010) */
```

Như thể hiện trên Hình 3.7, khi gặp biểu thức `GPIOA->ODR`, trình biên dịch không tìm chuỗi ký tự `"ODR"` trong bộ nhớ mà thực hiện phép cộng tĩnh `0x4002 0000 + 0x14 = 0x4002 0014`, sau đó sinh trực tiếp lệnh ghi bộ nhớ `STR` qua bus AHB1 xuống thanh ghi phần cứng `GPIOA_ODR` để đưa tín hiệu ra chân `PA6`. Tương tự, lệnh `GPIOA->IDR` được dịch thẳng thành lệnh đọc `LDR` tại địa chỉ `0x4002 0010`. Cách tiếp cận này vừa giúp mã nguồn rõ ràng, tường minh theo tên thanh ghi của RM0090, vừa không tốn thêm bất kỳ biến trung gian nào trên RAM so với việc dùng con trỏ địa chỉ thô.

---

## 3.7 Tính địa chỉ thanh ghi từ Base Address và Offset

Theo chuẩn thiết kế của STMicroelectronics, không gian địa chỉ ngoại vi 512 MB (`0x4000 0000` đến `0x5FFF FFFF`) được tổ chức theo mô hình phân cấp 4 cấp:

$$
\text{Địa chỉ thanh ghi} = \text{PERIPH-BASE} + \text{Bus-Offset} + \text{Peripheral-Offset} + \text{Register-Offset}
$$

Sơ đồ Hình 3.8 phóng to tuần tự qua đủ 4 cấp từ toàn bộ không gian nhớ 4 GB của Cortex-M4 → vùng `Peripherals` → trục bus `AHB1` → hai bảng thanh ghi cụ thể của `RCC` (`0x4002 3800`) và `GPIOA` (`0x4002 0000`) theo đúng RM0090 STM32F407:

<div align="center">

![Phóng to 4 cấp bản đồ địa chỉ ngoại vi STM32F407 từ không gian nhớ 4 GB đến RCC và GPIOA](assets/ch03/fig_03_8_periph_address_hierarchy.png)

*Hình 3.8 – Phóng to 4 cấp bản đồ bộ nhớ STM32F407 (RM0090): Không gian 4 GB → vùng `Peripherals` (`PERIPH_BASE`) → trục bus `AHB1` → bảng thanh ghi chi tiết của `RCC` (`0x4002 3800`) và `GPIOA` (`0x4002 0000`).*

</div>

Lần theo các vùng phóng to từ trái sang phải trên Hình 3.8, trong không gian nhớ 4 GB, vùng `Peripherals` bắt đầu tại `PERIPH_BASE = 0x4000 0000` (Cấp 1), bên trong chia thành các trục bus `APB1`, `APB2`, `AHB1` (`+0x0002 0000` → `0x4002 0000`) và `AHB2` (`+0x1000 0000` → `0x5000 0000`) (Cấp 2). Phóng to trục `AHB1`, mỗi ngoại vi chiếm một dải địa chỉ ranh giới cố định: `GPIOA_BASE` nằm ở `0x4002 0000` (`+0x0000`), tiếp theo là `GPIOB`..`GPIOI`, `CRC`, rồi `RCC_BASE` tại `0x4002 3800` (`+0x3800`) (Cấp 3). Khi phóng to tới Cấp 4, ta xác định ngay địa chỉ tuyệt đối của từng thanh ghi bằng cách cộng độ lệch (`Offset`), chẳng hạn `RCC_AHB1ENR` tại `0x4002 3800 + 0x30 = 0x4002 3830` và `GPIOA_ODR` tại `0x4002 0000 + 0x14 = 0x4002 0014`.

Ở đây cần phân biệt rõ hai ký hiệu thường gặp trong tệp tiêu đề `stm32f407xx.h`: **`GPIOA_BASE`** chỉ là một **hằng số nguyên 32-bit** mang giá trị địa chỉ bắt đầu của cổng A (`0x4002 0000`), chưa thể dùng trực tiếp để truy xuất thành viên bằng dấu `->`; còn **`GPIOA`** là **con trỏ cấu trúc** thu được sau khi ép kiểu `((GPIO_TypeDef *) GPIOA_BASE)`, cho phép ta đọc/ghi ngay các thanh ghi như `GPIOA->MODER` (`0x4002 0000`) hay `GPIOA->ODR` (`0x4002 0014`):

```c
#define PERIPH_BASE       0x40000000UL                 /* Cấp 1: Gốc vùng ngoại vi */
#define AHB1PERIPH_BASE   (PERIPH_BASE + 0x00020000UL) /* Cấp 2: Bus AHB1 = 0x4002 0000 */
#define GPIOA_BASE        (AHB1PERIPH_BASE + 0x0000UL) /* Cấp 3: Hằng địa chỉ cơ sở GPIOA */
#define GPIOA             ((GPIO_TypeDef *) GPIOA_BASE)/* Ép kiểu thành con trỏ cấu trúc */
/* Cấp 4: Truy xuất thanh ghi -> GPIOA->ODR tương ứng địa chỉ 0x4002 0000 + 0x14 = 0x4002 0014 */
```

### 3.7.1 Bảng tra cứu Base Address các khối ngoại vi chính trên STM32F407

| Trục Bus | Base Address của Bus | Ngoại vi | Offset ngoại vi so với Bus | Base Address của ngoại vi |
|:---:|:---:|:---:|:---:|:---:|
| **AHB1** | `0x40020000` | **GPIOA** | `+ 0x0000` | **`0x40020000`** |
| **AHB1** | `0x40020000` | **GPIOB** | `+ 0x0400` | **`0x40020400`** |
| **AHB1** | `0x40020000` | **GPIOC** | `+ 0x0800` | **`0x40020800`** |
| **AHB1** | `0x40020000` | **GPIOD** | `+ 0x0C00` | **`0x40020C00`** |
| **AHB1** | `0x40020000` | **GPIOE** | `+ 0x1000` | **`0x40021000`** |
| **AHB1** | `0x40020000` | **RCC**   | `+ 0x3800` | **`0x40023800`** |
| **APB1** | `0x40000000` | **TIM2**  | `+ 0x0000` | **`0x40000000`** |
| **APB1** | `0x40000000` | **USART2**| `+ 0x4400` | **`0x40004400`** |
| **APB2** | `0x40010000` | **TIM1**  | `+ 0x0000` | **`0x40010000`** |
| **APB2** | `0x40010000` | **USART1**| `+ 0x1000` | **`0x40011000`** |
| **APB2** | `0x40010000` | **ADC1**  | `+ 0x2000` | **`0x40012000`** |

---

## 3.8 Thao tác bit trên thanh ghi 32 bit

> [!NOTE] **Vì sao ghi |= và &= ~, không ghi thẳng =**
> Một thanh ghi 32 bit chứa các trường điều khiển của nhiều chân ngoại vi khác nhau. Nếu ghi trực tiếp `MODER = (1 << 12)`, toàn bộ các bit còn lại sẽ bị xóa về 0, làm sai lệch cấu hình của các chân khác trên cùng Port. Do đó, quy trình chuẩn gồm hai bước độc lập: sử dụng phép toán `&= ~(3 << 12)` để xóa riêng hai bit [13:12] của chân PA6 về 00, sau đó dùng phép toán `|= (1 << 12)` để thiết lập giá trị mới. Toàn bộ các bit của các chân khác được bảo toàn tuyệt đối.

Mỗi thanh ghi 32-bit của STM32F407 được cấu thành từ 32 bit điều khiển phần cứng độc lập. Khi cần thay đổi trạng thái của một bit chức năng, **nguyên tắc cốt lõi là tuyệt đối không được làm ảnh hưởng đến trạng thái của các bit còn lại trong cùng thanh ghi**.

Để đảm bảo nguyên tắc này, 4 kỹ thuật mặt nạ bit cơ bản được áp dụng:

### 3.8.1 Đặt bit lên mức 1 (SET BIT) — phép toán OR `|=`
- **Mục đích:** Kích hoạt một tính năng phần cứng mà vẫn giữ nguyên các cấu hình khác.
- **Cú pháp:** `Thanh_Ghi |= (1UL << Vị_Trí_Bit);`
- **Ví dụ:** Cấp xung nhịp cho PORTA bằng cách bật Bit 0 trong `RCC_AHB1ENR`:
  ```c
  RCC->AHB1ENR |= (1UL << 0); // Chỉ có Bit 0 bị ép lên 1, các bit khác giữ nguyên
  ```

### 3.8.2 Xóa bit về mức 0 (CLEAR BIT) — phép toán AND kết hợp đảo `&= ~`
- **Mục đích:** Tắt một tính năng hoặc xóa cấu hình cũ về 0 trước khi nạp giá trị mới.
- **Cú pháp:** `Thanh_Ghi &= ~(1UL << Vị_Trí_Bit);`
- **Ví dụ:** Tắt đèn LED1 Onboard trên chân PA6 (Active-LOW: mức 1 tắt, mức 0 sáng) bằng cách kéo PA6 lên mức 1:
  ```c
  GPIOA->ODR |= (1UL << 6);   // Tắt LED1 PA6
  GPIOA->ODR &= ~(1UL << 6);  // Bật LED1 PA6 (Kéo về 0)
  ```
- **Xóa một cụm 2-bit (Field Clear):** Thanh ghi `MODER` dùng 2 bit liên tiếp để quản lý chế độ của mỗi chân. Để xóa 2 bit cấu hình của chân PA6 (Bits [13:12]) về `00`, mặt nạ số 3 (nhị phân `0b11`) được áp dụng kết hợp phép đảo bit và phép AND:
  ```c
  GPIOA->MODER &= ~(3UL << (6 * 2)); // Xóa sạch 2 bit 13 và 12 về 00
  ```

### 3.8.3 Đảo trạng thái bit (TOGGLE BIT) — phép toán XOR `^=`
- **Mục đích:** Đảo trạng thái logic của chân I/O ($0 \rightarrow 1$ hoặc $1 \rightarrow 0$) để làm nhấp nháy đèn LED.
- **Cú pháp:** `Thanh_Ghi ^= (1UL << Vị_Trí_Bit);`
- **Ví dụ:** Đảo trạng thái đèn LED1 Onboard (PA6):
  ```c
  GPIOA->ODR ^= (1UL << 6); // Đảo trạng thái chân PA6 sau mỗi chu kỳ
  ```

### 3.8.4 Kiểm tra trạng thái bit (CHECK BIT) — phép toán AND `&`
- **Mục đích:** Đọc trạng thái nút bấm từ thanh ghi `IDR` hoặc kiểm tra cờ báo trong thanh ghi `SR`.
- **Cú pháp:** `if ((Thanh_Ghi & (1UL << Vị_Trí_Bit)) != 0)`
- **Ví dụ:** Kiểm tra nút nhấn WK_UP trên chân PA0 (Active-HIGH: nhấn = 1):
  ```c
  if ((GPIOA->IDR & (1UL << 0)) != 0) {
      // Nút nhấn WK_UP đang được nhấn!
  }
  ```

---

## 3.9 Chia chương trình thành mô-đun `.h` và `.c`

Trong các dự án kỹ thuật chuyên nghiệp, toàn bộ mã nguồn không bao giờ được viết dồn vào một file `main.c` duy nhất. Chương trình bắt buộc phải được chia nhỏ thành các **Mô-đun chức năng (Modules)** độc lập (ví dụ: mô-đun `led`, mô-đun `button`, mô-đun `uart`).

Mỗi mô-đun luôn bao gồm một cặp file song hành:
- **File tiêu đề (`.h` - Interface):** Đóng vai trò là bản giao diện lập trình. Chỉ chứa các khai báo nguyên mẫu hàm (Function Prototypes), các hằng số `#define`, và kiểu dữ liệu `struct`. Tuyệt đối không chứa phần thân hàm thực thi.
- **File nguồn (`.c` - Implementation):** Chứa các dòng mã thuật toán chi tiết, phần thân thực thi của hàm, và các biến lưu trữ cục bộ.

<div align="center">

![Sơ đồ quy trình biên dịch Compile và liên kết Link](assets/ch02/fig_050.png)

*Hình 3.9 – Sơ đồ quy trình biên dịch (Compile) độc lập từng file .c và liên kết (Link) tạo file firmware.*

</div>

### 3.9.1 Cơ chế bảo vệ file tiêu đề (Header Guard)

Khi nhiều file `.c` cùng gọi `#include "led.h"`, nội dung của file tiêu đề có thể bị nhân bản nhiều lần, gây ra lỗi nghiêm trọng `Redefinition of struct` khi biên dịch. Mọi file `.h` chuẩn bắt buộc phải được bọc trong bộ ba chỉ thị tiền xử lý **Header Guard**:

```c
#ifndef __LED_H
#define __LED_H

#include <stdint.h>

// Các khai báo nguyên mẫu hàm:
void LED_Init(void);
void LED1_Toggle(void);

#endif /* __LED_H */
```

### 3.9.2 Phân biệt Định nghĩa (Definition) và Khai báo tham chiếu (`extern`)

- **Định nghĩa (Definition):** Là hành vi yêu cầu trình biên dịch cấp phát một ô nhớ vật lý thực sự trong RAM. **Chỉ được phép xuất hiện duy nhất 1 lần trong toàn bộ dự án** tại một file `.c`:
  ```c
  // Trong file led.c:
  uint8_t g_led_blink_mode = 1; // Cấp phát 1 byte ô nhớ trên RAM
  ```
- **Khai báo tham chiếu (`extern`):** Báo cho các file khác biết rằng ô nhớ này đã tồn tại ở một nơi khác trong hệ thống mà không xin cấp phát thêm RAM:
  ```c
  // Trong file led.h:
  extern uint8_t g_led_blink_mode; // Cho phép file main.c đọc/ghi biến này an toàn
  ```

---

## 3.10 Ví dụ hoàn chỉnh trên kit F4VE

Chương trình mẫu dưới đây minh họa sự kết hợp hoàn hảo giữa kỹ thuật ép kiểu con trỏ CMSIS, thao tác bit-masking và phần cứng thực tế của **Kit STM32F407VET6**:
- **Nút nhấn WK_UP (PA0):** Cấu hình ngõ vào Input, mức tích cực HIGH (nhấn = 1, nhả = 0).
- **Đèn LED1 Onboard (PA6):** Cấu hình ngõ ra Output Push-Pull, **mức tích cực LOW (kéo về 0 là SÁNG, kéo lên 1 là TẮT)**.

```c
/**
 * ============================================================================
 * @file    main_baremetal.c
 * @brief   Chương trình mẫu Bare-Metal đọc nút nhấn PA0 điều khiển LED PA6
 *          trên Kit phát triển STM32F407VET6 (ARM Cortex-M4)
 * ============================================================================
 */

#include <stdint.h>

/* ========================================================================== */
/* BƯỚC 1: ĐỊNH NGHĨA CẤU TRÚC ÁNH XẠ THANH GHI CHUẨN CMSIS                   */
/* ========================================================================== */

typedef struct {
    volatile uint32_t MODER;    /*!< Chế độ hoạt động của chân,          Offset: 0x00 */
    volatile uint32_t OTYPER;   /*!< Kiểu ngõ ra (Push-Pull/Open-Drain), Offset: 0x04 */
    volatile uint32_t OSPEEDR;  /*!< Tốc độ chuyển mạch,                 Offset: 0x08 */
    volatile uint32_t PUPDR;    /*!< Cấu hình điện trở kéo nội bộ,       Offset: 0x0C */
    volatile uint32_t IDR;      /*!< Đọc mức logic ngõ vào,              Offset: 0x10 */
    volatile uint32_t ODR;      /*!< Xuất mức logic ngõ ra,              Offset: 0x14 */
    volatile uint32_t BSRR;     /*!< Thiết lập/xóa bit nhanh nguyên tử,  Offset: 0x18 */
    volatile uint32_t LCKR;     /*!< Khóa cấu hình chân,                 Offset: 0x1C */
    volatile uint32_t AFR[2];   /*!< Chức năng thay thế AFRL và AFRH,   Offset: 0x20 */
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR;            /*!< Điều khiển dao động,           Offset: 0x00 */
    volatile uint32_t PLLCFGR;       /*!< Cấu hình bộ PLL,               Offset: 0x04 */
    volatile uint32_t CFGR;          /*!< Cấu hình phân phối xung,       Offset: 0x08 */
    volatile uint32_t CIR;           /*!< Quản lý ngắt xung,             Offset: 0x0C */
    volatile uint32_t AHB1RSTR;      /*!< Reset ngoại vi AHB1,           Offset: 0x10 */
    volatile uint32_t AHB2RSTR;      /*!< Reset ngoại vi AHB2,           Offset: 0x14 */
    volatile uint32_t AHB3RSTR;      /*!< Reset ngoại vi AHB3,           Offset: 0x18 */
    uint32_t RESERVED0;              /*!< Đệm canh chỉnh,                Offset: 0x1C */
    volatile uint32_t APB1RSTR;      /*!< Reset ngoại vi APB1,           Offset: 0x20 */
    volatile uint32_t APB2RSTR;      /*!< Reset ngoại vi APB2,           Offset: 0x24 */
    uint32_t RESERVED1[2];           /*!< Đệm canh chỉnh,                Offset: 0x28 */
    volatile uint32_t AHB1ENR;       /*!< Bật xung ngoại vi AHB1,        Offset: 0x30 */
} RCC_TypeDef;

/* ========================================================================== */
/* BƯỚC 2: ĐỊNH VỊ TỌA ĐỘ VẬT LÝ VÀ ÉP KIỂU CON TRỎ CẤU TRÚC                  */
/* ========================================================================== */

#define GPIOA_BASE          (0x40020000UL)  /*!< Base Address của cổng GPIOA trên AHB1 */
#define RCC_BASE            (0x40023800UL)  /*!< Base Address của khối RCC trên AHB1   */

#define GPIOA               ((GPIO_TypeDef *) GPIOA_BASE)
#define RCC                 ((RCC_TypeDef *) RCC_BASE)

/* ========================================================================== */
/* BƯỚC 3: CHƯƠNG TRÌNH ĐIỀU KHIỂN CHÍNH (MAIN)                               */
/* ========================================================================== */

int main(void) {
    /* ---------------------------------------------------------------------- */
    /* 1. CẤP XUNG CLOCK: Bật bit 0 (GPIOAEN) trong thanh ghi RCC_AHB1ENR     */
    /* ---------------------------------------------------------------------- */
    RCC->AHB1ENR |= (1UL << 0);

    /* ---------------------------------------------------------------------- */
    /* 2. CẤU HÌNH CHÂN PA0 (Nút nhấn WK_UP Onboard - Active HIGH):           */
    /*    - Chế độ Input Mode (00) tại cặp bit MODER[1:0]                     */
    /* ---------------------------------------------------------------------- */
    GPIOA->MODER &= ~(3UL << (0 * 2));   // Xóa 2 bit MODER0 về 00: Chế độ Input

    /* ---------------------------------------------------------------------- */
    /* 3. CẤU HÌNH CHÂN PA6 (Đèn LED1 Onboard - Active LOW):                  */
    /*    - Chế độ Output Mode (01) tại cặp bit MODER[13:12]                  */
    /*    - Kiểu Push-Pull tại bit OTYPER[6] (Mức 0)                          */
    /*    - Khởi tạo ban đầu: TẮT LED (kéo PA6 lên mức cao 1)                 */
    /* ---------------------------------------------------------------------- */
    GPIOA->MODER &= ~(3UL << (6 * 2));   // Xóa sạch 2 bit MODER6
    GPIOA->MODER |=  (1UL << (6 * 2));   // Ghi 01: Chế độ General Purpose Output
    GPIOA->OTYPER &= ~(1UL << 6);        // Ghi 0: Kiểu Push-Pull

    // Tắt LED1 ban đầu: Ghi 1 vào bit 6 (Active-LOW: 1 là Tắt)
    GPIOA->BSRR = (1UL << 6);

    /* ---------------------------------------------------------------------- */
    /* 4. VÒNG LẶP ĐIỀU KHIỂN THỜI GIAN THỰC (SUPER LOOP)                     */
    /* ---------------------------------------------------------------------- */
    while (1) {
        // Kiểm tra bit 0 trong thanh ghi IDR để đọc trạng thái chân PA0
        if ((GPIOA->IDR & (1UL << 0)) != 0) {
            /* NÚT NHẤN WK_UP ĐANG ĐƯỢC NHẤN (PA0 ở mức cao 1):
             * -> BẬT SÁNG LED1 Onboard: Kéo chân PA6 xuống mức thấp 0.
             * Sử dụng thanh ghi BSRR ghi bit BR6 (Bit 6 + 16 = 22) nguyên tử: */
            GPIOA->BSRR = (1UL << (6 + 16));
        } else {
            /* NÚT NHẤN ĐANG ĐƯỢC NHẢ (PA0 ở mức thấp 0):
             * -> TẮT LED1 Onboard: Kéo chân PA6 lên mức cao 1.
             * Sử dụng thanh ghi BSRR ghi bit BS6 (Bit 6) nguyên tử: */
            GPIOA->BSRR = (1UL << 6);
        }
    }
}
```

---

## 3.11 Tóm tắt chương

> [!NOTE]
> Chương này chưa có bài thực hành riêng. Bài thực hành đầu tiên của giáo trình là **Lab 04 (nhấp nháy LED1 trên PA6)**. Các kiến thức của chương này được dùng ở mọi bài thực hành sau đó.

1. **Bản chất Bare-metal:** Là phương pháp can thiệp trực tiếp vào các thanh ghi chức năng phần cứng (SFR) được ánh xạ trong không gian địa chỉ phẳng 4GB của lõi Cortex-M4 mà không qua hệ điều hành.
2. **Kiểu dữ liệu `<stdint.h>`:** Bắt buộc sử dụng các kiểu dữ liệu kích thước cố định (`uint8_t`, `uint16_t`, `uint32_t`) để đảm bảo tính chính xác tuyệt đối về độ rộng thanh ghi phần cứng khi biên dịch.
3. **Phân vùng bộ nhớ biến:** Biến toàn cục và biến tĩnh (`static`) lưu tại RAM Data/BSS tồn tại suốt chương trình; biến cục bộ lưu tại Stack tự động giải phóng khi hàm kết thúc.
4. **Từ khóa `volatile`:** Ngăn chặn trình biên dịch tự ý tối ưu hóa đọc từ thanh ghi cache CPU, bắt buộc CPU phải đọc/ghi trực tiếp vào ô nhớ RAM thật trong mọi lần truy xuất. Bắt buộc dùng cho thanh ghi phần cứng, biến chia sẻ trong ngắt ISR và biến chia sẻ giữa các task RTOS.
5. **Cấu trúc Struct Mapping:** Tận dụng tính chất sắp xếp liên tiếp của `struct` trong ngôn ngữ C kết hợp ép kiểu con trỏ hằng `((GPIO_TypeDef *) GPIOA_BASE)` để ánh xạ toàn bộ cụm thanh ghi ngoại vi, cho phép truy xuất trực quan qua toán tử `->`.
6. **Công thức tính địa chỉ tuyệt đối:** $\text{Address} = \text{PERIPH-BASE} + \text{Bus-Offset} + \text{Peripheral-Offset} + \text{Register-Offset}$.
7. **Thao tác bit-masking:** Nắm vững công thức SET bit (`|=`), CLEAR bit (`&= ~`), TOGGLE bit (`^=`) và CHECK bit (`&`) để kiểm soát chính xác từng chân I/O mà không làm thay đổi các chân lân cận.
8. **Quy chuẩn kit F4VE:** LED1 (PA6) và LED2 (PA7) có mức tích cực **Active-LOW** (kéo về 0 là sáng, kéo lên 1 là tắt); Nút nhấn WK_UP (PA0) có mức tích cực **Active-HIGH**.

---

## 3.12 Câu hỏi ôn tập lý thuyết

1. Phân tích sự khác biệt về mặt cấu trúc phần cứng giữa việc điều khiển cổng I/O trên vi điều khiển 8-bit (8051) và vi điều khiển 32-bit (STM32F4). Tại sao STM32 bắt buộc phải dùng kiểu cấu trúc `struct` để quản lý cổng?
2. Tại sao trong lập trình nhúng chuyên nghiệp, việc sử dụng các kiểu dữ liệu như `int`, `unsigned long` lại bị coi là thực hành xấu? Nêu ưu điểm của thư viện `<stdint.h>`.
3. Phân biệt sự khác nhau giữa biến toàn cục (`global`), biến cục bộ (`local`) và biến tĩnh (`static` trong hàm) về: vị trí cấp phát trên bộ nhớ RAM, thời gian tồn tại và phạm vi truy cập.
4. Trình bày chi tiết cơ chế tối ưu hóa của trình biên dịch có thể gây ra lỗi treo hệ thống như thế nào nếu lập trình viên quên khai báo từ khóa `volatile` cho một cờ sự kiện được cập nhật bên trong hàm ngắt.
5. Giải thích ý nghĩa của từng thành phần trong câu lệnh macro kinh điển:  
   `#define GPIOA ((GPIO_TypeDef *) 0x40020000UL)`
6. Kỹ thuật mảng đệm (Padding array) trong `struct` giải quyết vấn đề gì khi ánh xạ các thanh ghi phần cứng có khoảng cách ô nhớ bị phân mảnh (Reserved memory)?
7. Viết các biểu thức C thao tác bit trên thanh ghi `GPIOA->MODER` (32-bit) để:
   - Xóa cấu hình cũ của chân PA7 (Bits [15:14]) về `00`.
   - Cấu hình chân PA7 thành chế độ General Purpose Output (`01`).
8. Phân biệt sự khác nhau giữa file tiêu đề `.h` và file nguồn `.c`. Giải thích cơ chế bảo vệ của bộ ba chỉ thị Header Guard (`#ifndef`, `#define`, `#endif`).

---

## 3.13 Bài tập áp dụng và Lập trình Driver

### 3.13.1 Tính toán địa chỉ thanh ghi bằng tay

Biết rằng trong tài liệu STMicroelectronics RM0090:
- Địa chỉ gốc của phân vùng ngoại vi: `PERIPH_BASE = 0x40000000UL`.
- Bus AHB1 nằm cách `PERIPH_BASE` một khoảng `0x00020000UL`.
- Khối ngoại vi cổng GPIOD nằm cách bus AHB1 một khoảng `0x0C00UL`.
- Thanh ghi xuất dữ liệu ra `ODR` nằm ở độ lệch `Offset = 0x14`.
1. Hãy tính toán địa chỉ vật lý tuyệt đối dạng số Hex của thanh ghi `GPIOD->ODR`.
2. Viết câu lệnh C sử dụng con trỏ hằng để ghi giá trị `0x00001000UL` (bật chân PD12) vào ô nhớ trên mà không dùng bất kỳ file header thư viện nào.

### 3.13.2 Xây dựng Driver Module điều khiển 2 LED Onboard

Hãy viết một mô-đun phần mềm chuẩn gồm cặp file:
- File `led_driver.h`: Chứa Header Guard, định nghĩa macro và các nguyên mẫu hàm `LED_Init()`, `LED1_On()`, `LED1_Off()`, `LED2_Toggle()`.
- File `led_driver.c`: Chứa mã nguồn Bare-metal CMSIS cài đặt các hàm trên để điều khiển LED1 (PA6) và LED2 (PA7) trên Kit STM32F407VET6 (Lưu ý: cả hai LED đều là Active-LOW).

> [!TIP] **Đáp án gợi ý:**
> - **Bài tập 1:**
>   1. Địa chỉ $\text{GPIOD->ODR} = 0x40000000 + 0x00020000 + 0x0C00 + 0x14 = \mathbf{0x40020C14UL}$.
>   2. `*(volatile uint32_t *)0x40020C14UL = 0x00001000UL;`
>
> - **Bài tập 2:**
>   ```c
>   /* led_driver.h */
>   #ifndef LED_DRIVER_H
>   #define LED_DRIVER_H
>
>   void LED_Init(void);
>   void LED1_On(void);     /* PA6: mức 0 là sáng */
>   void LED1_Off(void);
>   void LED2_Toggle(void); /* PA7 */
>
>   #endif /* LED_DRIVER_H */
>   ```
>   ```c
>   /* led_driver.c */
>   #include "led_driver.h"
>   #include "stm32f4xx.h"
>
>   #define LED1_PIN    6
>   #define LED2_PIN    7
>
>   void LED_Init(void) {
>       RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
>       GPIOA->BSRR = (1U << LED1_PIN) | (1U << LED2_PIN); /* Tắt cả hai LED trước */
>       GPIOA->MODER &= ~((3U << (LED1_PIN * 2)) | (3U << (LED2_PIN * 2)));
>       GPIOA->MODER |=  ((1U << (LED1_PIN * 2)) | (1U << (LED2_PIN * 2)));
>   }
>
>   void LED1_On(void) {
>       GPIOA->BSRR = (1U << (LED1_PIN + 16));
>   }
>
>   void LED1_Off(void) {
>       GPIOA->BSRR = (1U << LED1_PIN);
>   }
>
>   void LED2_Toggle(void) {
>       GPIOA->ODR ^= (1U << LED2_PIN);
>   }
>   ```

---

## 3.14 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 2: Memory map & Chapter 8: General-purpose I/Os (GPIO).
2. ARM Limited, *Cortex Microcontroller Software Interface Standard (CMSIS) Core Management*, CMSIS-Core Documentation.
3. ISO/IEC, *ISO/IEC 9899:1999 - Programming languages — C (C99 Standard)*, Section 7.18: Integer types `<stdint.h>`.
4. Michael Barr, *Embedded C Coding Standard*, Barr Group, 2018.
5. STMicroelectronics, *STM32F407xx Datasheet: Arm Cortex-M4 32-bit MCU+FPU*, Section 4: Memory mapping.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 2: Quản lý xung nhịp hệ thống Clock Tree và Khởi động](Chuong_02_Quan_Ly_Xung_Nhip_He_Thong_Clock_Tree_Va_Khoi_Dong.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 4: Cổng vào ra đa năng (GPIO) và Điều khiển cơ bản →](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_03 #bare_metal #stdint #volatile #con_tro #struct_mapping #cmsis #bit_masking #header_guard #kit_vet6 #pa6 #pa0 #rm0090
