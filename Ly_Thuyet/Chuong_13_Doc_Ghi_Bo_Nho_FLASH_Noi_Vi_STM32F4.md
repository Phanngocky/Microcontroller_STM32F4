> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 12: Truyền thông nối tiếp UART và USART](Chuong_12_Truyen_Thong_Noi_Tiep_UART_Va_USART.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 14: Giao tiếp I2C →](Chuong_14_Giao_Tiep_I2C.md)

---

# Chương 13: Đọc Ghi bộ nhớ FLASH nội vi STM32F4

> [!NOTE]
> > **Tóm tắt nội dung chương:**
> - Bản chất vật lý của bộ nhớ bất biến NOR Flash: Đặc tính sau khi xóa là `0xFF`, quá trình lập trình chỉ cho phép chuyển bit từ $1 \rightarrow 0$, cơ chế bảo toàn dữ liệu khi mất nguồn và tuổi thọ chu kỳ ghi/xóa (Flash Endurance).
> - Bản đồ quy hoạch bộ nhớ Flash trên STM32F407: Vùng nhớ chương trình chính (Main Flash Memory 512KB/1MB chia thành các Sector không đồng đều từ 16KB đến 128KB), Vùng nhớ nạp hệ thống (System Memory 30KB chứa Bootloader ST), Vùng nhớ lập trình một lần (OTP 512 bytes), và Vùng cấu hình bảo vệ (Option Bytes).
> - Cơ chế an toàn 2 tầng và Trình tự mở khóa Unlock: Nạp chuỗi khóa bí mật `KEY1 = 0x45670123` và `KEY2 = 0xCDEF89AB` vào thanh ghi `FLASH_KEYR`, nguyên tắc khóa lại sau khi thao tác.
> - Kỹ thuật xóa bộ nhớ: Xóa từng Sector (Sector Erase) và Xóa toàn bộ chip (Mass Erase). Cấu hình dải điện áp và độ rộng song song `PSIZE[1:0]` trong thanh ghi `FLASH_CR`.
> - Kỹ thuật lập trình và đọc dữ liệu: Đọc bộ nhớ trực tiếp qua con trỏ bộ nhớ (Memory-mapped access), cấu hình Wait States `LATENCY` kết hợp bộ tăng tốc ART Accelerator; quy trình ghi từng Word 32-bit và giám sát cờ bận `BSY`.
> - Kỹ thuật Mô phỏng EEPROM (EEPROM Emulation): Quy hoạch Sector 7 làm vùng nhớ lưu trữ tham số cấu hình thiết bị, cấu trúc đóng gói dữ liệu an toàn với Header, Version và mã kiểm tra tính toàn vẹn CRC/Checksum.
> - Các cấp độ bảo vệ an ninh phần mềm: Bảo vệ chống đọc mã nguồn Flash (Readout Protection - RDP Level 0, Level 1, Level 2) và Bảo vệ chống ghi đè Sector (Write Protection - WRP).
> - Lập trình thực chiến song song: Bare-Metal CMSIS (thao tác trực tiếp thanh ghi bitmask) và Thư viện chuẩn STM32Cube HAL.
> - Phân tích cấu trúc tham số `FLASH_EraseInitTypeDef`, ngữ cảnh nội bộ `FLASH_ProcessTypeDef`, Bảng Master API tra cứu toàn diện hàm HAL Flash, Hệ thống Macro quản lý Wait States và ART Cache, Bảng phân tích 8 lỗi thường gặp kinh điển (Stale Cache Data, cờ lỗi tồn đọng, sai VoltageRange, Bus stall trong lúc xóa, lỗi căn lề PGAERR, nguy cơ Bricking với RDP Level 2).
> - 4 bài toán ứng dụng thực tế có mã nguồn hoàn chỉnh: Bộ đếm số lần khởi động hệ thống (Boot Counter), lưu trữ cấu hình mạng/hiệu chuẩn cảm biến (User Settings Storage), đọc định danh OTP, và kích hoạt bảo mật phần cứng RDP.

> [!NOTE] Mục tiêu học tập
> Sau khi hoàn thành chương này, sinh viên có khả năng:
> 1. Trình bày được kiến trúc vật lý NOR Flash, cấu trúc phân bổ các Sector không đồng đều trên STM32F407 theo tài liệu RM0090.
> 2. Giải thích cơ chế bảo vệ 2 tầng và thực hiện đúng quy trình nạp khóa `KEY1` và `KEY2` vào `FLASH_KEYR` để mở khóa.
> 3. Nắm vững bản chất hóa lý của quá trình xóa (Erase: toàn bộ bit về 1) và lập trình (Programming: chỉ cho phép 1 về 0).
> 4. Cấu hình chu kỳ chờ `LATENCY` (5 Wait States tại 168 MHz) và khai thác bộ tăng tốc ART Accelerator đạt hiệu năng 0-Wait State.
> 5. Thiết kế cấu trúc dữ liệu mô phỏng EEPROM trên Sector 7 (`0x08060000`) với Magic Number và Checksum đảm bảo toàn vẹn dữ liệu.
> 6. Sử dụng thuần thục các hàm API HAL Flash (Erase, Program, Lock/Unlock, Option Bytes) và các Macro điều khiển Latency / Cache.
> 7. Phân tích các cấp độ bảo vệ chống sao chép RDP (Level 0, 1, 2) và nhận diện, khắc phục 8 lỗi phần cứng nghiêm trọng khi đọc ghi Flash nội vi.

> [!NOTE] Kiến thức cần có
> - Cấu trúc Bus Matrix AHB, bộ đệm I-Code, D-Code và S-Bus kết nối Flash (Chương 01).
> - Tần số xung nhịp HCLK = 168 MHz từ HSE 8 MHz (Chương 02).
> - Thao tác con trỏ ép kiểu trong C và truy xuất ô nhớ trực tiếp Memory-Mapped I/O (Chương 03).
> - Cấu trúc `struct`, phép toán logic bitwise và thuật toán kiểm tra toàn vẹn Checksum / CRC.

---

## 13.1 Tổng quan về Bộ nhớ FLASH trong Hệ thống Vi điều khiển STM32F407

Trong kiến trúc hệ thống vi điều khiển nhúng, bộ nhớ được phân chia thành hai nhóm chính:
- **Bộ nhớ khả biến (Volatile Memory - SRAM):** Tốc độ truy xuất cực nhanh theo từng chu kỳ xung nhịp CPU, nhưng toàn bộ dữ liệu sẽ **bị xóa sạch ngay khi mất nguồn điện**. Thích hợp lưu trữ biến tạm thời, ngăn xếp Stack và vùng nhớ Heap.
- **Bộ nhớ bất biến (Non-volatile Memory - Flash Memory):** Có khả năng **duy trì và bảo toàn dữ liệu vĩnh viễn** kể cả khi tắt nguồn cấp điện. Thích hợp lưu trữ mã chương trình thực thi (Firmware), bảng vector ngắt và các tham số cấu hình hệ thống cần ghi nhớ lâu dài.

```
                  BẢN ĐỒ KHÔNG GIAN BỘ NHỚ ARM CORTEX-M4 (4 GB)
 ┌────────────────────────────────────────────────────────────────────────┐
 │ 0xFFFFFFFF ┌────────────────────────────────────────────────────────┐   │
 │            │ System Control Space (NVIC, SysTick, Core Registers)   │   │
 │ 0xE0000000 ├────────────────────────────────────────────────────────┤   │
 │            │ Peripherals (Ngoại vi APB1, APB2, AHB1, AHB2)          │   │
 │ 0x40000000 ├────────────────────────────────────────────────────────┤   │
 │            │ SRAM (Bộ nhớ RAM tạm thời: 128KB SRAM1 + 64KB CCM/SRAM2)│   │
 │ 0x20000000 ├────────────────────────────────────────────────────────┤   │
 │            │ VÙNG NHỚ MÃ LỆNH (CODE BLOCK - 512 MB)                 │   │
 │            │  • 0x1FFF 0000: System Memory (Bootloader nạp sẵn)     │   │
 │            │  • 0x0800 0000: BỘ NHỚ FLASH CHÍNH (MAIN FLASH MEMORY) │   │
 │ 0x00000000 └────────────────────────────────────────────────────────┘   │
 └────────────────────────────────────────────────────────────────────────┘
```

![Hình 13.1: Kết nối giao tiếp bộ nhớ Flash trong kiến trúc hệ thống STM32F4 (Trích từ RM0090 Figure 3)](assets/ch13/fig_03_flash_interface.png)

#### Nguyên lý hoạt động và chức năng các khối bên trong giao diện bộ nhớ Flash

Theo tài liệu STMicroelectronics RM0090 (Chương 3 - Embedded Flash memory interface), giao diện bộ nhớ Flash của STM32F407 được tích hợp trực tiếp trên bus ma trận của hệ thống, bao gồm các khối chức năng chính sau:

1. **Khối mảng nhớ chính Flash (Main Flash Memory Array):**
   - Dung lượng tổng cộng 1024 KB (1 MB) trên vi điều khiển STM32F407VET6, được tổ chức thành 12 Sector vật lý có kích thước không đều nhau (Sector 0 đến 3 có dung lượng 16 KB; Sector 4 có dung lượng 64 KB; Sector 5 đến 11 có dung lượng 128 KB mỗi sector).
   - Địa chỉ bắt đầu từ `0x08000000` đến `0x080FFFFF`, được truy xuất thông qua giao diện bus dữ liệu 128-bit chuyên dụng.

2. **Bộ tăng tốc bộ nhớ thời gian thực ART Accelerator (Adaptive Real-Time Memory Accelerator):**
   - Do tốc độ đọc vật lý của ô nhớ Flash chỉ đạt khoảng 30 MHz trong khi CPU Cortex-M4 hoạt động ở tần số lên đến 168 MHz, khối ART Accelerator được tích hợp để giải quyết hiện tượng nghẽn cổ chai truy xuất dữ liệu:
     - **Bộ đệm tìm nạp trước (Instruction Prefetch Buffer - 128-bit):** Tự động đọc trước từ nhớ Flash 128-bit tiếp theo (chứa 4 lệnh 32-bit hoặc 8 lệnh 16-bit Thumb-2) trong khi CPU đang thực thi các lệnh trước đó.
     - **Bộ nhớ đệm lệnh (Instruction Cache - I-Cache):** Gồm 64 dòng cache, mỗi dòng rộng 128-bit. Khi CPU thực hiện các vòng lặp mã lệnh đã có trong I-Cache, các lệnh được nạp thẳng vào CPU trong 0 chu kỳ chờ (0-wait state).
     - **Bộ nhớ đệm dữ liệu hằng số (Data Cache - D-Cache):** Gồm 8 dòng cache 128-bit dùng để lưu trữ các bảng tra cứu hoặc hằng số dạng `const` trong Flash, tăng tốc tối đa các phép toán đọc bảng.

3. **Khối điều khiển lập trình và xóa Flash (Flash Memory Controller):**
   - Quản lý các chu trình vật lý nạp điện áp cao để lập trình ghi (Programming) hoặc xóa điện tích (Erasing):
     - **Lập trình ghi:** Hỗ trợ kích thước truy xuất theo Byte (8-bit), Half-word (16-bit), Word (32-bit) hoặc Double-word (64-bit), phụ thuộc vào mức điện áp cấp nguồn $V_{\text{DD}}$ thông qua trường `PSIZE[1:0]` trên thanh ghi `FLASH_CR`.
     - **Thao tác xóa:** Hỗ trợ xóa riêng từng Sector (`SER`) hoặc xóa toàn bộ mảng nhớ Mass Erase (`MER`).
   - Cung cấp các cờ phản hồi trạng thái: cờ bận `BSY`, cờ hoàn tất `EOP`, và các cờ lỗi phần cứng (`WRPERR` - bảo vệ ghi, `PGAERR` - lỗi căn chỉnh địa chỉ, `PGPERR` - lỗi chuỗi lập trình).

4. **Khối thanh ghi điều khiển và bảo mật (Registers & Security Stage):**
   - `FLASH_ACR` (Access Control Register): Cấu hình số chu kỳ chờ đọc `LATENCY` (5 wait states cho 168 MHz), kích hoạt bộ đệm Prefetch, bật/tắt I-Cache và D-Cache.
   - `FLASH_KEYR`: Thanh ghi khóa bảo vệ tránh phần mềm ghi nhầm vào Flash. Để mở khóa, phần mềm bắt buộc phải ghi tuần tự hai khóa mở chuẩn `KEY1 = 0x45670123` và `KEY2 = 0xCDEF89AB`.
   - `FLASH_OPTCR` (Option Control Register): Cấu hình bảo vệ đọc RDP (Readout Protection: Level 0, Level 1, Level 2) và bảo vệ chống ghi cho từng sector riêng biệt WRP (Write Protection).

### 13.1.1 Nguyên lý vật lý của Bộ nhớ NOR Flash

Bộ nhớ Flash tích hợp bên trong STM32F407 thuộc công nghệ **NOR Flash**. Để làm việc chính xác với bộ nhớ này, người kỹ sư nhúng bắt buộc phải nắm vững 3 quy luật vật lý then chốt:

```
                  QUY LUẬT CHUYỂN ĐỔI BIT TRONG BỘ NHỚ FLASH
                ┌──────────────────────────────────────────────┐
                │ TRẠNG THÁI SAU KHI XÓA (ERASED STATE):       │
                │ Toàn bộ các bit đều bằng 1 (Mỗi byte = 0xFF) │
                └──────────────────────┬───────────────────────┘
                                       │
                                       ▼ Lập trình (Programming)
                ┌──────────────────────────────────────────────┐
                │ TRẠNG THÁI ĐÃ GHI DỮ LIỆU:                   │
                │ Chỉ cho phép chuyển bit từ: 1 ──► 0          │
                │ KHÔNG THỂ chuyển từng bit từ: 0 ──► 1        │
                └──────────────────────┬───────────────────────┘
                                       │
                                       ▼ Muốn đưa bit 0 trở lại thành 1?
                ┌──────────────────────────────────────────────┐
                │ BẮT BUỘC PHẢI XÓA NGUYÊN CẢ SECTOR (ERASE)   │
                └──────────────────────────────────────────────┘
```

1. **Trạng thái mặc định sau khi xóa (Erased State):**
   Khi một khối nhớ Flash được xóa, toàn bộ các transistor cổng trôi (Floating Gate) đều được phóng điện tích, khiến cho **tất cả các bit trong vùng nhớ đó đều trở về mức logic $1$**. Một ô nhớ vừa xóa xong sẽ luôn đọc ra giá trị `0xFF` (theo byte) hoặc `0xFFFFFFFF` (theo word).
2. **Quy luật chỉ cho phép chuyển từ $1 \rightarrow 0$:**
   Quá trình nạp dữ liệu (Programming) chỉ có thể nạp thêm điện tích vào cổng trôi để ép các bit từ mức **$1$ chuyển về mức $0$**. Phần cứng **hoàn toàn không thể chuyển một bit đơn lẻ từ $0$ trở lại mức $1$**.
3. **Phải xóa theo khối (Sector Erase):**
   Nếu một ô nhớ đang mang giá trị `0x00` mà phần mềm cần ghi dữ liệu mới vào đó, thao tác bắt buộc là **phải thực hiện lệnh Xóa (Erase) nguyên cả Sector** chứa ô nhớ đó để toàn bộ vùng nhớ quay về `0xFF`, sau đó mới được phép ghi dữ liệu mới.
4. **Độ bền chu kỳ ghi/xóa (Flash Endurance):**
   Mỗi lần xóa và ghi lại làm suy hao dần lớp oxide cách điện của cổng trôi. Nhà sản xuất STMicroelectronics cam kết tuổi thọ tối thiểu của bộ nhớ Flash trên STM32F4 là **10.000 chu kỳ xóa/ghi** đối với vùng lưu trữ dữ liệu, với thời gian bảo toàn dữ liệu lên tới **20 năm ở $55^\circ\text{C}$**.

---

## 13.2 Bản đồ Phân bổ Sector và Quy hoạch Bộ nhớ Flash (RM0090)

Bộ nhớ Flash chính trên dòng STM32F407 được phân chia thành **các Sector có kích thước không đồng đều (Non-uniform Sectors)**. Đây là thiết kế tối ưu của STMicroelectronics: các Sector nhỏ ở đầu (16KB) dùng để chứa bảng Vector ngắt và mã khởi động, trong khi các Sector lớn ở cuối (128KB) dùng để chứa chương trình ứng dụng dung lượng lớn hoặc dữ liệu người dùng.

### 13.2.1 Bảng quy hoạch địa chỉ các Sector Flash trên STM32F407

| Phân vùng | Tên Sector | Kích thước | Dải địa chỉ bắt đầu | Dải địa chỉ kết thúc | Khuyến nghị sử dụng trong dự án |
|:---|:---:|:---:|:---|:---|:---|
| **Vùng nhớ**<br>**hệ thống** | **Sector 0** | **16 Kbytes** | `0x0800 0000` | `0x0800 3FFF` | Bảng Vector Table, Reset Handler, Startup Code |
| | **Sector 1** | **16 Kbytes** | `0x0800 4000` | `0x0800 7FFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 2** | **16 Kbytes** | `0x0800 8000` | `0x0800 BFFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 3** | **16 Kbytes** | `0x0800 C000` | `0x0800 FFFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 4** | **64 Kbytes** | `0x0801 0000` | `0x0801 FFFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 5** | **128 Kbytes**| `0x0802 0000` | `0x0803 FFFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 6** | **128 Kbytes**| `0x0804 0000` | `0x0805 FFFF` | Mã chương trình thực thi (Firmware Application) |
| | **Sector 7** | **128 Kbytes**| **`0x0806 0000`** | **`0x0807 FFFF`** | ⭐ **VÙNG DỮ LIỆU NGƯỜI DÙNG / MÔ PHỎNG EEPROM** *(Kịch trần bản 512KB VET6)* |
| **Bản mở rộng**<br>*(Chỉ có trên*<br>*bản 1MB VGT6)* | **Sector 8** | **128 Kbytes**| `0x0808 0000` | `0x0809 FFFF` | Dành riêng cho bản chip 1 Mbyte |
| | **Sector 9** | **128 Kbytes**| `0x080A 0000` | `0x080B FFFF` | Dành riêng cho bản chip 1 Mbyte |
| | **Sector 10**| **128 Kbytes**| `0x080C 0000` | `0x080D FFFF` | Dành riêng cho bản chip 1 Mbyte |
| | **Sector 11**| **128 Kbytes**| **`0x080E 0000`** | **`0x080F FFFF`** | ⭐ **VÙNG DỮ LIỆU NGƯỜI DÙNG (BẢN 1MB)** |

<div align="center">

![Bảng 13.1: Bản đồ tổ chức các Sector bộ nhớ Flash STM32F40x/41x (Trích từ RM0090 Table 5)](assets/ch13/table_05_flash_organization.png)

*Hình 13.1 – Bản đồ tổ chức các Sector bộ nhớ Flash STM32F40x/41x [RM0090, Table 5].*

</div>

> [!IMPORTANT] **Quy tắc an toàn sống còn khi chọn Sector lưu dữ liệu:**
> - Kit vi điều khiển **STM32F407VET6** sở hữu dung lượng Flash là **512 Kbytes** (gồm $8$ Sectors: từ Sector 0 đến Sector 7).
> - Để không vô tình ghi đè hoặc xóa mất mã chương trình đang chạy khiến chip bị treo (HardFault), kỹ sư lập trình **chỉ được phép chọn Sector cuối cùng nằm ngoài phạm vi mã code biên dịch**. Với chip 512KB VET6, vị trí lý tưởng nhất là **Sector 7 (`0x0806 0000`)**. Với chip 1MB VGT6, vị trí lý tưởng là **Sector 11 (`0x080E 0000`)**.

### 13.2.2 Các phân vùng Flash chuyên dụng khác
1. **Vùng nhớ hệ thống (System Memory - `0x1FFF 0000`, dung lượng 30 KB):**
   Chứa chương trình nạp Bootloader cố định do STMicroelectronics ghi sẵn từ nhà máy. Khi chân `BOOT0 = 1` và `BOOT1 = 0`, vi điều khiển sẽ khởi động từ vùng này để cho phép người dùng nạp lại Firmware qua cổng UART1, UART3, CAN hoặc cổng USB DFU mà không cần mạch nạp ST-Link.
2. **Vùng nhớ OTP (One-Time Programmable - `0x1FFF 7800`, dung lượng 512 Bytes):**
   Cho phép người dùng ghi dữ liệu bản quyền (như số Serial thiết bị, địa chỉ MAC, mã hóa License). Vùng này chỉ cho phép ghi **đúng 1 lần duy nhất**; sau khi đã khóa các bit Lock Byte tương ứng, dữ liệu sẽ bị đóng băng vĩnh viễn và không có bất kỳ lệnh nào có thể xóa hay sửa đổi được nữa.
3. **Vùng Option Bytes (`0x1FFF C000`, dung lượng 16 Bytes):**
   Quản lý cấu hình phần cứng mức thấp: cấp độ bảo vệ chống sao chép ngược RDP, bảo vệ chống ghi WRP, mức điện áp Reset BOR, và cấu hình Watchdog phần cứng/phần mềm.

---

## 13.3 Cơ chế Khóa Bảo vệ và Trình tự Mở khóa (Unlock Sequence)

Để ngăn chặn các đoạn mã chạy lỗi, con trỏ hoang dã (Dangling Pointer) hoặc xung sụt áp làm vô tình kích hoạt lệnh xóa hay ghi đè lên bộ nhớ Flash, mạch điều khiển Flash trên STM32F4 được trang bị một **cơ chế bảo vệ 2 tầng phần cứng nghiêm ngặt**:

```
                       CƠ CHẾ MỞ KHÓA BẢO VỆ THANH GHI FLASH
 Mặc định sau Reset: Bit LOCK = 1 trong thanh ghi FLASH_CR ──► Khóa cứng toàn bộ quyền ghi/xóa!
                                   │
                                   ▼
 Ghi mã khóa bí mật lần 1: FLASH_KEYR = 0x45670123 (KEY1)
                                   │
                                   ▼
 Ghi mã khóa bí mật lần 2: FLASH_KEYR = 0xCDEF89AB (KEY2)
                                   │
                                   ▼
 Phần cứng tự động mở: Bit LOCK tự động xóa về 0 ──► CHO PHÉP THỰC HIỆN XÓA / GHI!
                                   │
                                   ▼ (Sau khi thao tác xong)
 Khóa bảo vệ an toàn:  Ghi bit LOCK = 1 trong FLASH_CR ──► Đóng khóa bảo vệ trở lại!
```

- **Mã khóa bí mật theo chuẩn RM0090:**
  $$\text{FLASH-KEY1} = \text{0x45670123}$$
  $$\text{FLASH-KEY2} = \text{0xCDEF89AB}$$
- **Quy tắc thực thi bắt buộc:** Phải ghi đúng `KEY1` trước rồi mới ghi `KEY2`. Nếu ghi sai thứ tự hoặc ghi sai giá trị, phần cứng sẽ phát hiện dấu hiệu bất thường và lập tức **khóa cứng thanh ghi `FLASH_CR` vĩnh viễn** cho đến khi có tín hiệu System Reset tiếp theo.

---

## 13.4 Quy trình Xóa Bộ nhớ Flash (Sector Erase & Mass Erase)

### 13.4.1 Phân tích các bit điều khiển xóa trong thanh ghi `FLASH_CR`

- **`SER` (Bit 1 - Sector Erase):** Bật chế độ xóa Sector.
- **`SNB[3:0]` (Bits 6:3 - Sector Number):** Chọn mã số Sector cần xóa ($0$ đến $11$).
- **`PSIZE[1:0]` (Bits 9:8 - Program Size):** Cấu hình độ rộng song song khi thao tác:
  - `00`: $\times 8$ (Byte) — Áp dụng khi nguồn nuôi $V_{\text{DD}} = 1.8\text{V} - 2.1\text{V}$.
  - `01`: $\times 16$ (Half-Word) — Áp dụng khi $V_{\text{DD}} = 2.1\text{V} - 2.7\text{V}$.
  - `10`: **$\times 32$ (Word)** — Áp dụng khi $V_{\text{DD}} = 2.7\text{V} - 3.6\text{V}$ (Chuẩn thông dụng $3.3\text{V}$).
  - `11`: $\times 64$ (Double-Word) — Yêu cầu cấp thêm điện áp nạp ngoài $V_{\text{PP}}$.
- **`STRT` (Bit 16 - Start):** Kích hoạt phần cứng bắt đầu quy trình xóa vật lý.

### 13.4.2 Trình tự xóa Sector ở tầng thanh ghi Bare-Metal

```c
/**
 * @brief Xóa một Sector chỉ định trên bộ nhớ Flash bằng Bare-Metal CMSIS
 * @param sector_num: Mã số Sector cần xóa (0 đến 11)
 * @return 0 nếu thành công, mã lỗi nếu thất bại
 */
uint8_t Flash_Erase_Sector(uint8_t sector_num) {
    // 1. Chờ cho đến khi bộ điều khiển Flash không còn bận (BSY = 0)
    while (FLASH->SR & FLASH_SR_BSY);

    // 2. Kiểm tra nếu Flash đang bị khóa thì mở khóa
    if (FLASH->CR & FLASH_CR_LOCK) {
        FLASH->KEYR = 0x45670123;
        FLASH->KEYR = 0xCDEF89AB;
    }

    // 3. Xóa các cờ lỗi cũ nếu có trong thanh ghi trạng thái FLASH_SR
    FLASH->SR = (FLASH_SR_EOP | FLASH_SR_OPERR | FLASH_SR_WRPERR |
                 FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR);

    // 4. Cấu hình chế độ xóa Sector và chọn mã Sector
    FLASH->CR &= ~(FLASH_CR_SNB | FLASH_CR_PSIZE);
    FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos);                // PSIZE = 10b (x32 với VDD 3.3V)
    FLASH->CR |= (sector_num << FLASH_CR_SNB_Pos);          // Chọn số Sector
    FLASH->CR |= FLASH_CR_SER;                              // Bật bit Sector Erase

    // 5. Phát lệnh bắt đầu xóa (STRT = 1)
    FLASH->CR |= FLASH_CR_STRT;

    // 6. Đứng chờ mạch phần cứng hoàn tất việc phóng điện tích (BSY = 0)
    while (FLASH->SR & FLASH_SR_BSY);

    // 7. Tắt bit SER để trả Flash về trạng thái an toàn
    FLASH->CR &= ~FLASH_CR_SER;

    // 8. Đóng khóa bảo vệ trở lại
    FLASH->CR |= FLASH_CR_LOCK;

    return 0; // Xóa thành công
}
```

> **Ghi chu:** **Thời gian thực thi lệnh xóa:**
> Khác với RAM (ghi xóa trong vài nano-giây), thao tác xóa Flash là quá trình biến đổi hóa-lý phóng điện tích trên diện tích silicon lớn. Quá trình xóa một Sector 128KB (Sector 5 đến 7) tiêu tốn thời gian thực từ **$1.0\text{ s}$ đến $2.0\text{ s}$**. Trong thời gian này, cờ `BSY` sẽ duy trì mức 1 và CPU sẽ bị giam chân tại chỗ nếu dùng cơ chế Polling.

---

## 13.5 Quy trình Đọc và Ghi Dữ liệu (Flash Programming & Reading)

### 13.5.1 Kỹ thuật Đọc dữ liệu trực tiếp qua con trỏ C (Memory-Mapped Access)

Do không gian bộ nhớ Flash được ánh xạ trực tiếp (**Memory-Mapped I/O**) vào không gian địa chỉ $4\text{ GB}$ của lõi vi xử lý ARM Cortex-M4 bắt đầu từ mốc `0x0800 0000`, việc đọc dữ liệu từ Flash **hoàn toàn đơn giản và tức thời giống hệt như đọc một mảng dữ liệu trong RAM**:

```c
/**
 * @brief Đọc trực tiếp một Word 32-bit từ địa chỉ Flash bất kỳ
 */
uint32_t Flash_Read_Word(uint32_t address) {
    // Ép kiểu địa chỉ thành con trỏ volatile trỏ tới số nguyên 32-bit không dấu
    return (*(__IO uint32_t*)address);
}
```

#### Cấu hình Wait States (`LATENCY`) và Bộ tăng tốc ART Accelerator:
Tốc độ truy xuất tối đa của linh kiện Flash nội vi chỉ khoảng $30\text{ MHz}$. Khi CPU ARM Cortex-M4 chạy ở tốc độ cực đại $168\text{ MHz}$, nó chạy nhanh gấp hơn 5 lần tốc độ đáp ứng của Flash. Để tránh lỗi đọc lệnh sai, thanh ghi **`FLASH_ACR` (Access Control Register)** bắt buộc phải được cấu hình:
- **`LATENCY = 5WS` (5 Wait States):** Bắt CPU phải chờ 5 chu kỳ xung nhịp mỗi khi đọc 1 lệnh từ Flash.
- **Kích hoạt ART Accelerator (`ICEN = 1`, `DCEN = 1`, `PRFTEN = 1`):** Bộ tăng tốc độc quyền của STMicroelectronics tích hợp bộ đệm Prefetch, bộ nhớ đệm lệnh (Instruction Cache) và đệm dữ liệu (Data Cache) 128-bit, giúp CPU thực thi các vòng lặp từ Flash với hiệu năng gần như tương đương **0-Wait State** ($210\text{ DMIPS}$ tại $168\text{ MHz}$).

![Bảng 13.2: Số chu kỳ chờ (Wait states / LATENCY) theo tần số xung nhịp HCLK (Trích từ RM0090 Table 10)](assets/ch13/table_10_wait_states_latency.png)

![Hình 13.2: Cơ chế thực thi lệnh tuần tự của bộ tăng tốc ART Accelerator (Trích từ RM0090 Figure 5)](assets/ch13/fig_05_art_accelerator_execution.png)

---

### 13.5.2 Kỹ thuật Ghi một Word 32-bit vào Flash

```c
/**
 * @brief Ghi một giá trị Word 32-bit vào ô nhớ Flash
 * @param address: Địa chỉ ghi (bắt buộc phải chia hết cho 4)
 * @param data: Giá trị số 32-bit cần ghi
 */
uint8_t Flash_Write_Word(uint32_t address, uint32_t data) {
    // 1. Kiểm tra địa chỉ phải căn lề 4-byte (Word-aligned)
    if (address % 4 != 0) return 1; // Lỗi địa chỉ không căn lề

    // 2. Chờ Flash rảnh (BSY = 0)
    while (FLASH->SR & FLASH_SR_BSY);

    // 3. Mở khóa nếu cần
    if (FLASH->CR & FLASH_CR_LOCK) {
        FLASH->KEYR = 0x45670123;
        FLASH->KEYR = 0xCDEF89AB;
    }

    // 4. Bật chế độ lập trình Programming (PG = 1) và đặt kích thước x32
    FLASH->CR &= ~FLASH_CR_PSIZE;
    FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos); // x32
    FLASH->CR |= FLASH_CR_PG;

    // 5. Thực hiện ghi dữ liệu trực tiếp vào ô nhớ qua con trỏ
    *(__IO uint32_t*)address = data;

    // 6. Chờ cho đến khi quá trình ghi hoàn tất (BSY = 0)
    while (FLASH->SR & FLASH_SR_BSY);

    // 7. Tắt bit PG
    FLASH->CR &= ~FLASH_CR_PG;

    // 8. Khóa Flash trở lại
    FLASH->CR |= FLASH_CR_LOCK;

    // 9. Đọc kiểm tra lại dữ liệu vừa ghi (Verify)
    if (*(__IO uint32_t*)address != data) {
        return 2; // Ghi thất bại
    }

    return 0; // Ghi thành công
}
```

---

## 13.6 Kỹ thuật Mô phỏng EEPROM (EEPROM Emulation)

### 13.6.1 Tại sao STM32F4 không có EEPROM nội vi?
Các dòng vi điều khiển 8-bit cổ điển (như ATmega328P hay PIC) thường có sẵn vài Kbytes bộ nhớ EEPROM cho phép ghi xóa theo từng byte độc lập. Tuy nhiên, trên vi điều khiển 32-bit hiệu năng cao như STM32F407, việc tích hợp thêm một module EEPROM trên cùng đế silicon với lõi ARM $168\text{ MHz}$ sẽ làm tăng chi phí sản xuất và kích thước chip đáng kể.

Thay vào đó, STMicroelectronics đề xuất giải pháp kỹ thuật tiêu chuẩn công nghiệp: **Sử dụng chính một Sector Flash trống ở cuối để mô phỏng bộ nhớ EEPROM (EEPROM Emulation)**.

### 13.6.2 Thiết kế cấu trúc dữ liệu lưu trữ cấu hình thiết bị (User Config Struct)

Để đảm bảo dữ liệu cấu hình lưu trong Flash không bị lỗi khi tắt nguồn đột ngột, cấu trúc dữ liệu chuẩn mực được định nghĩa bao gồm:
1. **Magic Number (`0xA5A55A5A`):** Dấu hiệu nhận biết xem Sector Flash này đã được ghi dữ liệu hợp lệ hay chưa, hay vẫn đang ở trạng thái trống nguyên bản (`0xFFFFFFFF`).
2. **Version:** Phiên bản của cấu trúc dữ liệu để hỗ trợ nâng cấp Firmware sau này.
3. **Payload Data:** Các biến tham số thực tế cần lưu (Địa chỉ IP, Tốc độ Baud, Ngưỡng nhiệt độ cảnh báo, Hiệu chuẩn cảm biến).
4. **Checksum / CRC32:** Mã kiểm tra toàn vẹn toán học để chống đọc dữ liệu rác.

```c
#define CONFIG_MAGIC_HEADER   0xA5A55A5A
#define CONFIG_FLASH_SECTOR   7
#define CONFIG_FLASH_ADDR     0x08060000 // Địa chỉ bắt đầu của Sector 7

/* Cấu trúc dữ liệu cấu hình thiết bị */
typedef struct {
    uint32_t magic;          // Luôn bằng 0xA5A55A5A nếu cấu hình hợp lệ
    uint32_t version;        // Phiên bản cấu hình (Ví dụ: 1)
    uint32_t boot_count;     // Số lần vi điều khiển đã khởi động
    float    temp_threshold; // Ngưỡng nhiệt độ cảnh báo (°C)
    uint32_t baudrate;       // Tốc độ truyền thông UART
    uint32_t checksum;       // Mã kiểm tra toàn vẹn dữ liệu
} DeviceConfig_t;
```

---

## 13.7 Các Cấp độ Bảo vệ Bộ nhớ Flash (Readout Protection - RDP)

Để bảo vệ tài sản trí tuệ và ngăn chặn đối thủ sao chép ngược (Reverse Engineering) mã nguồn nhị phân đã nạp vào Flash thông qua cổng nạp mạch ST-Link/JTAG, STM32F4 cung cấp khối **Bảo vệ chống đọc (Readout Protection - RDP)** được cấu hình qua thanh ghi `FLASH_OPTCR`:

```
               BA CẤP ĐỘ BẢO VỆ CHỐNG SAO CHÉP MÃ NGUỒN FLASH (RDP)
┌────────────────────────────────────────────────────────────────────────┐
│ CẤP ĐỘ 0 (LEVEL 0 - MÃ 0xAA): KHÔNG BẢO VỆ (MẶC ĐỊNH KHI XUẤT XƯỞNG)   │
│ • Cổng JTAG/SWD toàn quyền đọc, ghi, xóa và gỡ lỗi (Debug) Flash.      │
├────────────────────────────────────────────────────────────────────────┤
│ CẤP ĐỘ 1 (LEVEL 1 - MÃ BẤT KỲ KHÁC 0xAA VÀ 0xCC): BẢO VỆ THƯƠNG MẠI    │
│ • Khi cắm mạch nạp ST-Link/JTAG vào: CPU bị CẤM ĐỌC TOÀN BỘ VÙNG FLASH.│
│ • Chỉ có mã lệnh nội vi của chính chip mới được phép đọc Flash.        │
│ • Nếu cố tình hạ cấp từ Level 1 về Level 0:                            │
│   Phần cứng TỰ ĐỘNG XÓA SẠCH TOÀN BỘ FLASH (Mass Erase) để hủy mã!     │
├────────────────────────────────────────────────────────────────────────┤
│ CẤP ĐỘ 2 (LEVEL 2 - MÃ 0xCC): BẢO VỆ TỐI CAO - KHÓA CHẾT VĨNH VIỄN     │
│ • Cổng nạp JTAG/SWD bị CẮT CẦU CHÌ VẬT LÝ, vô hiệu hóa hoàn toàn.      │
│ • KHÔNG THỂ HẠ CẤP, KHÔNG THỂ NẠP LẠI, KHÔNG BAO GIỜ MỞ ĐƯỢC NỮA!      │
│ ⚠️ CẢNH BÁO: CHỈ SỬ DỤNG CHO SẢN PHẨM THƯƠNG MẠI CUỐI CÙNG TRƯỚC KHI BÁN│
└────────────────────────────────────────────────────────────────────────┘
```

![Hình 13.3: Các cấp độ bảo vệ chống đọc mã nguồn Flash RDP (Trích từ RM0090 Figure 6)](assets/ch13/fig_06_rdp_levels.png)

---

## 13.8 Hệ thống thanh ghi điều khiển Flash theo RM0090

```
                     BẢN ĐỒ THANH GHI NGOẠI VI FLASH (RM0090)
┌─────────────────┬──────────────────────────────────────────────────────────────────┐
│ Tên thanh ghi   │ Chức năng điều khiển cốt lõi                                     │
├─────────────────┼──────────────────────────────────────────────────────────────────┤
│ FLASH_ACR       │ Bật Wait States (LATENCY), bật đệm Prefetch, ICEN, DCEN          │
│ FLASH_KEYR      │ Ghi chuỗi mã khóa bí mật mở khóa FLASH_CR (KEY1 và KEY2)         │
│ FLASH_OPTKEYR   │ Ghi chuỗi mã khóa bí mật mở khóa ghi Option Bytes                │
│ FLASH_SR        │ Cờ trạng thái: BSY (Bận), EOP (Xong), WRPERR (Lỗi chống ghi),    │
│                 │ PGAERR (Lỗi căn lề địa chỉ), PGPERR (Lỗi song song), PGSERR      │
│ FLASH_CR        │ Bit khóa LOCK, bit xóa SER, bit nạp PG, mã Sector SNB[3:0],     │
│                 │ độ rộng PSIZE[1:0], bit khởi động xóa STRT                       │
│ FLASH_OPTCR     │ Cấu hình cấp độ bảo vệ RDP[7:0], bảo vệ ghi Sector nWRP[11:0]    │
└─────────────────┴──────────────────────────────────────────────────────────────────┘
```

---

## 13.9 Lập trình Thực chiến Bare-Metal CMSIS và Thư viện HAL

### 13.9.1 Triển khai Đọc/Ghi Flash hoàn chỉnh bằng Thư viện STM32Cube HAL

Thư viện HAL chuẩn hóa các thao tác phức tạp thông qua cấu trúc `FLASH_EraseInitTypeDef`:

```c
#include "stm32f4xx_hal.h"

#define USER_FLASH_ADDR   0x08060000 // Sector 7 (Bản 512KB)

/**
 * @brief Xóa và Ghi một mảng dữ liệu 32-bit vào Sector 7 bằng thư viện HAL
 */
HAL_StatusTypeDef Flash_HAL_WriteData(uint32_t *pData, uint32_t word_count) {
    HAL_StatusTypeDef status;
    FLASH_EraseInitTypeDef EraseInitStruct;
    uint32_t SectorError = 0;

    /* 1. Mở khóa bộ điều khiển Flash */
    HAL_FLASH_Unlock();

    /* 2. Cấu hình thông số xóa Sector 7 */
    EraseInitStruct.TypeErase    = FLASH_TYPEERASE_SECTORS;
    EraseInitStruct.VoltageRange = FLASH_VOLTAGE_RANGE_3; // 2.7V - 3.6V (x32)
    EraseInitStruct.Sector       = FLASH_SECTOR_7;
    EraseInitStruct.NbSectors    = 1;

    /* 3. Thực hiện lệnh xóa Sector */
    status = HAL_FLASHEx_Erase(&EraseInitStruct, &SectorError);
    if (status != HAL_OK) {
        HAL_FLASH_Lock();
        return status;
    }

    /* 4. Tiến hành ghi tuần tự từng Word 32-bit vào Flash */
    uint32_t current_addr = USER_FLASH_ADDR;
    for (uint32_t i = 0; i < word_count; i++) {
        status = HAL_FLASH_Program(FLASH_TYPEPROGRAM_WORD, current_addr, pData[i]);
        if (status != HAL_OK) {
            HAL_FLASH_Lock();
            return status;
        }
        current_addr += 4; // Nhảy 4 byte tiếp theo
    }

    /* 5. Khóa Flash lại để bảo vệ */
    HAL_FLASH_Lock();

    return HAL_OK;
}

/**
 * @brief Đọc mảng dữ liệu 32-bit từ Flash ra RAM
 */
void Flash_HAL_ReadData(uint32_t *pDest, uint32_t word_count) {
    uint32_t current_addr = USER_FLASH_ADDR;
    for (uint32_t i = 0; i < word_count; i++) {
        pDest[i] = *(__IO uint32_t*)current_addr;
        current_addr += 4;
    }
}
```

### 13.9.2 Triển khai Đọc/Ghi Khối Dữ liệu Hoàn chỉnh bằng Bare-Metal CMSIS

Dưới đây là module điều khiển Flash độc lập ở tầng thanh ghi Bare-Metal CMSIS (`stm32f4xx.h`), không phụ thuộc bất kỳ hàm thư viện nào:

```c
#include "stm32f4xx.h"
#include <stdint.h>

#define FLASH_USER_SECTOR   7
#define FLASH_USER_ADDR     0x08060000U // Sector 7 (128 Kbytes)

/**
 * @brief Mở khóa thanh ghi điều khiển Flash (FLASH_CR)
 */
static void Flash_BM_Unlock(void) {
    if (FLASH->CR & FLASH_CR_LOCK) {
        FLASH->KEYR = 0x45670123U; // KEY1 theo chuẩn RM0090
        FLASH->KEYR = 0xCDEF89ABU; // KEY2 theo chuẩn RM0090
    }
}

/**
 * @brief Đóng khóa bảo vệ thanh ghi FLASH_CR
 */
static void Flash_BM_Lock(void) {
    FLASH->CR |= FLASH_CR_LOCK;
}

/**
 * @brief Chờ bộ điều khiển Flash hoàn tất thao tác vật lý
 * @return 0 nếu thành công, 1 nếu timeout hoặc xảy ra lỗi phần cứng
 */
static uint8_t Flash_BM_WaitBusy(void) {
    uint32_t timeout = 0x00FFFFFFU;
    while (FLASH->SR & FLASH_SR_BSY) {
        if (--timeout == 0) return 1; // Lỗi quá thời gian chờ (Timeout)
    }
    // Kiểm tra các cờ lỗi phần cứng
    if (FLASH->SR & (FLASH_SR_WRPERR | FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR)) {
        return 2; // Xảy ra lỗi lập trình / bảo vệ ghi
    }
    return 0;
}

/**
 * @brief Xóa Sector người dùng chỉ định (Bare-metal)
 */
uint8_t Flash_BM_EraseSector(uint8_t sector_num) {
    if (Flash_BM_WaitBusy() != 0) return 1;

    Flash_BM_Unlock();

    // Xóa toàn bộ các cờ báo trạng thái lỗi cũ (ghi 1 để xóa cờ)
    FLASH->SR = (FLASH_SR_EOP | FLASH_SR_OPERR | FLASH_SR_WRPERR |
                 FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR);

    // Cấu hình: Xóa Sector (SER=1), chọn số Sector (SNB), độ rộng x32 (PSIZE=10b)
    FLASH->CR &= ~(FLASH_CR_SNB | FLASH_CR_PSIZE);
    FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos);                // Độ rộng 32-bit (Điện áp 2.7 - 3.6V)
    FLASH->CR |= ((uint32_t)sector_num << FLASH_CR_SNB_Pos);// Chọn Sector
    FLASH->CR |= FLASH_CR_SER;                              // Bật cờ Sector Erase

    // Bắt đầu quá trình xóa
    FLASH->CR |= FLASH_CR_STRT;

    // Đợi phần cứng phóng điện tích xong (BSY = 0)
    uint8_t res = Flash_BM_WaitBusy();

    // Hủy kích hoạt chế độ xóa Sector
    FLASH->CR &= ~FLASH_CR_SER;

    Flash_BM_Lock();
    return res;
}

/**
 * @brief Ghi một mảng các Word 32-bit vào vùng Flash chỉ định
 */
uint8_t Flash_BM_WriteBuffer(uint32_t start_addr, const uint32_t *pData, uint32_t word_count) {
    // Kiểm tra căn lề địa chỉ 4-byte (Word alignment)
    if ((start_addr & 0x03U) != 0) return 1;

    if (Flash_BM_WaitBusy() != 0) return 2;

    Flash_BM_Unlock();

    // Xóa các cờ lỗi cũ
    FLASH->SR = (FLASH_SR_EOP | FLASH_SR_OPERR | FLASH_SR_WRPERR |
                 FLASH_SR_PGAERR | FLASH_SR_PGPERR | FLASH_SR_PGSERR);

    for (uint32_t i = 0; i < word_count; i++) {
        uint32_t target_addr = start_addr + (i * 4U);

        // Cấu hình chế độ lập trình Programming (PG = 1) và độ rộng x32
        FLASH->CR &= ~FLASH_CR_PSIZE;
        FLASH->CR |= (2U << FLASH_CR_PSIZE_Pos); // x32
        FLASH->CR |= FLASH_CR_PG;

        // Thao tác ghi trực tiếp vào con trỏ bộ nhớ
        *(__IO uint32_t*)target_addr = pData[i];

        // Đợi ghi hoàn tất
        if (Flash_BM_WaitBusy() != 0) {
            FLASH->CR &= ~FLASH_CR_PG;
            Flash_BM_Lock();
            return 3; // Lỗi ghi
        }

        // Tắt bit lập trình
        FLASH->CR &= ~FLASH_CR_PG;

        // Xác thực tức thời (Verify): Nếu giá trị đọc ra khác dữ liệu ghi -> Lỗi!
        if (*(__IO uint32_t*)target_addr != pData[i]) {
            Flash_BM_Lock();
            return 4; // Lỗi xác thực dữ liệu (Verify Mismatch)
        }
    }

    Flash_BM_Lock();
    return 0; // Ghi toàn bộ dữ liệu thành công
}

/**
 * @brief Đọc khối dữ liệu từ Flash ra RAM (Memory-Mapped IO)
 */
void Flash_BM_ReadBuffer(uint32_t start_addr, uint32_t *pDest, uint32_t word_count) {
    for (uint32_t i = 0; i < word_count; i++) {
        pDest[i] = *(__IO uint32_t*)(start_addr + (i * 4U));
    }
}
```

---

### 13.9.3 Phân tích Cấu trúc Điều khiển và Cấu hình Xóa Flash (FLASH_EraseInitTypeDef & FLASH_ProcessTypeDef)

Trong thư viện STM32Cube HAL, quá trình xóa Flash (Sector Erase hoặc Mass Erase) được quản lý chặt chẽ thông qua cấu trúc tham số `FLASH_EraseInitTypeDef`, và trạng thái nội bộ của bộ điều khiển được theo dõi bởi biến toàn cục `pFlash` (kiểu `FLASH_ProcessTypeDef`).

#### 1. Cấu trúc cấu hình thao tác xóa `FLASH_EraseInitTypeDef`
```c
typedef struct {
    uint32_t TypeErase;   /*!< Kiểu xóa: FLASH_TYPEERASE_SECTORS (xóa Sector) hoặc FLASH_TYPEERASE_MASSERASE (toàn bộ chip) */
    uint32_t Banks;       /*!< Chọn Bank bộ nhớ: FLASH_BANK_1 (hoặc FLASH_BANK_2 trên dòng chip Dual-Bank)                */
    uint32_t Sector;      /*!< Chỉ số Sector khởi đầu: FLASH_SECTOR_0 đến FLASH_SECTOR_11                                 */
    uint32_t NbSectors;   /*!< Số lượng Sector liên tiếp cần xóa (tối thiểu là 1)                                          */
    uint32_t VoltageRange;/*!< Dải điện áp hoạt động xác định độ rộng song song PSIZE: RANGE_1 (x8), RANGE_2 (x16), RANGE_3 (x32) */
} FLASH_EraseInitTypeDef;
```

#### 2. Cấu trúc ngữ cảnh tiến trình Flash nội bộ `FLASH_ProcessTypeDef`
```c
typedef struct {
    __IO FLASH_ProcedureTypeDef ProcedureOnGoing; /*!< Tiến trình đang chạy: FLASH_PROC_NONE, _SECTERASE, _MASSERASE, _PROGRAM */
    __IO uint32_t               NbSectorsToErase; /*!< Số lượng Sector còn lại cần phải xóa                                    */
    __IO uint8_t                VoltageForErase;  /*!< Mức điện áp đang áp dụng cho phiên xóa                                 */
    __IO uint32_t               Sector;           /*!< Chỉ số Sector hiện thời đang được xóa vật lý                            */
    __IO uint32_t               Bank;             /*!< Ngân hàng Flash đang thao tác                                           */
    __IO uint32_t               Address;          /*!< Địa chỉ ô nhớ Flash đang được lập trình                                */
    HAL_LockTypeDef             Lock;             /*!< Khóa phần mềm bảo vệ chống truy cập đồng thời                           */
    __IO uint32_t               ErrorCode;        /*!< Mã lỗi phần cứng phát sinh gần nhất (PGAERR, PGPERR, WRPERR,...)        */
} FLASH_ProcessTypeDef;
```

---

### 13.9.4 Bảng tra cứu tổng hợp các hàm HAL FLASH thông dụng (Master API Table)

Bảng 13.1 cung cấp danh mục tra cứu toàn diện các hàm API của module `HAL_FLASH` và `HAL_FLASHEx`, phân loại theo vai trò mở khóa, lập trình dữ liệu, xóa khối nhớ và quản trị Option Bytes.

###### Bảng 13.1: Bảng tra cứu tổng hợp các hàm API HAL FLASH trên STM32F4
| Hàm API HAL | Việc làm / Chức năng | Tham số chính | Kiểu trả về | Tương đương Bare-metal | Lưu ý / Lỗi thường gặp |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `HAL_FLASH_Unlock()` | Mở khóa thanh ghi điều khiển `FLASH_CR` | Không có | `HAL_StatusTypeDef` | Ghi `KEY1` (`0x45670123`) & `KEY2` (`0xCDEF89AB`) vào `FLASH_KEYR` | Bắt buộc phải gọi trước bất kỳ lệnh xóa hoặc ghi nào; nếu thanh ghi đang mở thì hàm không gây lỗi. |
| `HAL_FLASH_Lock()` | Đóng khóa bảo vệ thanh ghi `FLASH_CR` | Không có | `HAL_StatusTypeDef` | Đặt bit `FLASH_CR_LOCK` | Luôn gọi ngay sau khi hoàn thành ghi/xóa để chống phá hỏng Flash khi sụt áp hoặc chạy sai mã. |
| `HAL_FLASH_Program()` | Lập trình (ghi) dữ liệu vào ô nhớ Flash (Chặn / Blocking) | `TypeProgram, Address, Data` | `HAL_StatusTypeDef` | Đặt bit `PG`, ép kiểu con trỏ ghi ô nhớ, chờ cờ `BSY = 0` | Ô nhớ đích bắt buộc phải được xóa về `0xFF` trước đó; chọn đúng kiểu `_BYTE`, `_HALFWORD`, `_WORD`, `_DOUBLEWORD`. |
| `HAL_FLASH_Program_IT()` | Khởi động tiến trình lập trình ô nhớ qua Ngắt bất đồng bộ | `TypeProgram, Address, Data` | `HAL_StatusTypeDef` | Bật bit ngắt `EOPIE`, ghi ô nhớ | Không chiếm dụng CPU; khi hoàn tất sẽ tự động kích hoạt callback `HAL_FLASH_EndOfOperationCallback()`. |
| `HAL_FLASHEx_Erase()` | Xóa một hoặc nhiều Sector hoặc xóa toàn bộ chip (Blocking) | `FLASH_EraseInitTypeDef *pEraseInit, uint32_t *SectorError` | `HAL_StatusTypeDef` | Cấu hình `SER`/`MER`, chọn `SNB`, bật `STRT`, vòng lặp chờ `BSY` | Thời gian xóa Sector lớn (128KB) có thể mất tới 1 - 2 giây; biến `SectorError` sẽ chứa số hiệu Sector lỗi nếu thất bại. |
| `HAL_FLASHEx_Erase_IT()` | Bắt đầu xóa Sector bằng cơ chế Ngắt bất đồng bộ | `FLASH_EraseInitTypeDef *pEraseInit` | `HAL_StatusTypeDef` | Bật ngắt `EOPIE` & `ERRIE`, bật `STRT` | CPU được giải phóng ngay; cần đảm bảo nguồn cấp ổn định trong toàn bộ thời gian xóa phần cứng. |
| `HAL_FLASH_WaitForLastOperation()` | Chờ tác vụ phần cứng Flash hoàn tất có giới hạn Timeout | `uint32_t Timeout` | `HAL_StatusTypeDef` | Vòng lặp thăm dò bit `FLASH_SR_BSY` | Tự động đọc và lưu mã lỗi phần cứng vào `pFlash.ErrorCode` nếu phát hiện cờ lỗi trong `FLASH_SR`. |
| `HAL_FLASH_GetError()` | Truy vấn mã lỗi phần cứng chi tiết của lần thao tác gần nhất | Không có | `uint32_t` | Trả về giá trị `pFlash.ErrorCode` | Trả về bitmask: `HAL_FLASH_ERROR_NONE`, `_WRP`, `_PGA`, `_PGP`, `_PGS`, `_OPERATION`. |
| `HAL_FLASH_OB_Unlock()` | Mở khóa thanh ghi cấu hình Option Bytes `FLASH_OPTCR` | Không có | `HAL_StatusTypeDef` | Ghi `OPTKEY1` (`0x08192A3B`) & `OPTKEY2` (`0x4C5D6E7F`) vào `FLASH_OPTKEYR` | Cần thiết trước khi thay đổi mức bảo vệ RDP hoặc bảo vệ chống ghi Sector (WRP). |
| `HAL_FLASH_OB_Lock()` | Đóng khóa bảo vệ thanh ghi Option Bytes `FLASH_OPTCR` | Không có | `HAL_StatusTypeDef` | Đặt bit `FLASH_OPTCR_OPTLOCK` | Ngăn chặn phần mềm độc hại hoặc rẽ nhánh ngoài ý muốn can thiệp vào cấu hình an ninh chip. |
| `HAL_FLASHEx_OBProgram()` | Cấu hình các tham số bảo mật và phần cứng trong Option Bytes | `FLASH_OBProgramInitTypeDef *pOBInit` | `HAL_StatusTypeDef` | Ghi các trường `RDP`, `nWRP`, `BOR_LEV` trong `FLASH_OPTCR` | Sau khi nạp cấu hình mới, bắt buộc phải gọi `HAL_FLASH_OB_Launch()` để áp dụng vào hệ thống. |
| `HAL_FLASH_OB_Launch()` | Nạp cấu hình Option Bytes mới vào hoạt động hệ thống | Không có | `HAL_StatusTypeDef` | Đặt bit `FLASH_OPTCR_OPTSTRT` | Lệnh này sẽ kích hoạt nạp lại Option Bytes và tự động Reset vi điều khiển nếu thay đổi mức RDP! |
| `HAL_FLASH_IRQHandler()` | Trình xử lý ngắt dùng chung của bộ điều khiển Flash | Không có | `void` | Phân giải cờ `EOP`, `OPERR`, `WRPERR`, `PGAERR` | Bắt buộc phải được đặt trong hàm vector ngắt `FLASH_IRQHandler()`. |

---

### 13.9.5 Hệ thống Macro thông dụng thao tác Bộ điều khiển FLASH

Bảng 13.2 tổng hợp các macro tối ưu hóa hiệu năng, giúp điều khiển cấu hình chu kỳ chờ Wait State, quản lý bộ tăng tốc ART Accelerator, và kiểm tra xóa nhanh các cờ lỗi phần cứng.

###### Bảng 13.2: Hệ thống Macro thông dụng thao tác FLASH trên STM32F4
| Nhóm chức năng | Tên Macro | Cú pháp sử dụng | Tác động thanh ghi | Mục đích & Trường hợp áp dụng |
| :--- | :--- | :--- | :--- | :--- |
| **Độ trễ truy xuất (Wait States)** | Thiết lập chu kỳ chờ Flash | `__HAL_FLASH_SET_LATENCY(__LATENCY__)` | `FLASH->ACR = (FLASH->ACR & ~FLASH_ACR_LATENCY) \| (__LATENCY__)` | Bắt buộc cấu hình: 5 Wait States (`FLASH_LATENCY_5`) khi chạy $168\text{ MHz}$ ở điện áp 3.3V. |
| | Đọc chu kỳ chờ hiện tại | `__HAL_FLASH_GET_LATENCY()` | Đọc trường `LATENCY[2:0]` trong `FLASH_ACR` | Kiểm tra xác nhận số chu kỳ chờ CPU đang áp dụng cho bus Flash. |
| **Bộ tăng tốc ART Accelerator** | Bật Prefetch Buffer | `__HAL_FLASH_PREFETCH_BUFFER_ENABLE()` | `FLASH->ACR \|= FLASH_ACR_PRFTEN` | Nạp trước dòng lệnh kế tiếp từ Flash, giảm tối đa hiện tượng nghẽn bus. |
| | Bật bộ đệm chỉ lệnh (ICache) | `__HAL_FLASH_INSTRUCTION_CACHE_ENABLE()` | `FLASH->ACR \|= FLASH_ACR_ICEN` | Bật cache lệnh 64-line x 128-bit, đưa hiệu năng thực thi lệnh đạt 0-Wait State. |
| | Bật bộ đệm dữ liệu (DCache) | `__HAL_FLASH_DATA_CACHE_ENABLE()` | `FLASH->ACR \|= FLASH_ACR_DCEN` | Bật cache dữ liệu hằng số (Literal pool) truy xuất qua D-Code bus. |
| | Reset bộ đệm dữ liệu (DCache) | `__HAL_FLASH_DATA_CACHE_RESET()` | Đặt và xóa bit `FLASH_ACR_DCRST` | **Bắt buộc:** Phải reset DCache sau khi ghi đè dữ liệu mới vào Flash để tránh đọc lại dữ liệu cũ từ Cache! |
| | Reset bộ đệm chỉ lệnh (ICache) | `__HAL_FLASH_INSTRUCTION_CACHE_RESET()` | Đặt và xóa bit `FLASH_ACR_ICRST` | Reset ICache khi nâng cấp firmware qua Bootloader (IAP). |
| **Quản lý Cờ Trạng thái** | Kiểm tra cờ trạng thái | `__HAL_FLASH_GET_FLAG(__FLAG__)` | `(FLASH->SR & (__FLAG__)) != 0` | Kiểm tra cờ bận `FLASH_FLAG_BSY`, cờ hoàn tất `FLASH_FLAG_EOP`. |
| | Xóa cờ trạng thái / lỗi | `__HAL_FLASH_CLEAR_FLAG(__FLAG__)` | `FLASH->SR = (__FLAG__)` (Ghi 1 để xóa) | Xóa các cờ lỗi: `FLASH_FLAG_WRPERR`, `_PGAERR`, `_PGPERR`, `_PGSERR`, `_OPERR`. |
| **Quản lý Ngắt Flash** | Kích hoạt nguồn ngắt Flash | `__HAL_FLASH_ENABLE_IT(__INTERRUPT__)` | Đặt bit `EOPIE` hoặc `ERRIE` trong `FLASH_CR` | Cho phép ngắt khi ghi/xóa xong hoặc khi phát sinh lỗi phần cứng. |
| | Vô hiệu hóa ngắt Flash | `__HAL_FLASH_DISABLE_IT(__INTERRUPT__)` | Xóa bit tương ứng trong `FLASH_CR` | Tắt ngắt Flash khi quay lại chế độ xử lý đồng bộ Polling. |

---

### 13.9.6 Bảng các lỗi thường gặp khi lập trình FLASH với HAL (Troubleshooting Table)

Bảng 13.3 tổng hợp 8 lỗi thường gặp kinh điển nhất khi thao tác đọc ghi Flash nội vi trên STM32F4, phân tích cơ chế vật lý gốc rễ và đưa ra giải pháp triệt để.

###### Bảng 13.3: 8 lỗi thường gặp kinh điển khi lập trình FLASH HAL trên STM32F4
| STT | Tên lỗi thường gặp / Hiện tượng | Triệu chứng thực tế | Cơ chế lỗi gốc rễ (Root Cause) | Giải pháp triệt để |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Ghi đè trực tiếp lên ô nhớ Flash chưa xóa** | Dữ liệu sau khi ghi không đúng như mong đợi (bị méo bit logic AND), hoặc hàm trả về lỗi `PGSERR` (Programming Sequence Error). | Bản chất vật lý của bộ nhớ NOR Flash chỉ cho phép phóng điện tích để chuyển bit từ $1 \rightarrow 0$. Khi ô nhớ chưa xóa (vẫn còn chứa các bit 0 cũ), việc ghi giá trị mới sẽ thực hiện phép toán logic AND giữa dữ liệu cũ và dữ liệu mới ($A_ {\text{mới}} = A_ {\text{cũ}} \ \& \ D_ {\text{ghi}}$). Nếu vi phạm trình tự, phần cứng kích hoạt cờ `PGSERR`. | Luôn luôn thực hiện xóa Sector chứa ô nhớ đó về trạng thái trắng tinh (`0xFFFFFFFF`) trước khi thực hiện bất kỳ lệnh ghi nào. |
| **2** | **Lỗi Cache dữ liệu cũ (Stale Data do Data Cache)** | Đã xóa và ghi thành công dữ liệu mới vào Flash, nhưng khi dùng con trỏ đọc ra kiểm tra vẫn nhận được giá trị dữ liệu cũ trước khi ghi! | Bộ tăng tốc ART Accelerator lưu trữ các dòng dữ liệu 128-bit trong bộ đệm Data Cache (DCache). Khi CPU ghi vào Flash qua thanh ghi ngoại vi, dữ liệu trong bộ nhớ vật lý đã đổi nhưng bản sao trong DCache không tự động cập nhật (Cache Incoherency). Lệnh đọc sau đó trúng Cache Hit và trả về dữ liệu cũ. | Tắt DCache trước khi ghi, và sau khi ghi xong thực hiện reset bộ đệm dữ liệu bằng cặp macro: `__HAL_FLASH_DATA_CACHE_DISABLE()`, `__HAL_FLASH_DATA_CACHE_RESET()`, rồi bật lại `__HAL_FLASH_DATA_CACHE_ENABLE()`. |
| **3** | **Quên xóa cờ lỗi tồn đọng trước khi Erase / Program** | Lệnh `HAL_FLASH_Program()` hoặc `HAL_FLASHEx_Erase()` luôn thất bại và trả về `HAL_ERROR` ngay tại lần gọi đầu tiên sau khi khởi động lại. | Thanh ghi `FLASH_SR` lưu trữ các cờ lỗi phần cứng (`WRPERR`, `PGAERR`, `PGPERR`, `PGSERR`). Các cờ này không tự động biến mất khi Reset mềm. Thư viện HAL kiểm tra đầu hàm: nếu có bất kỳ cờ lỗi nào đang bật, nó sẽ từ chối thao tác ngay lập tức. | Luôn xóa sạch tất cả các cờ lỗi trước khi bắt đầu phiên làm việc: `__HAL_FLASH_CLEAR_FLAG(FLASH_FLAG_EOP \| FLASH_FLAG_OPERR \| FLASH_FLAG_WRPERR \| FLASH_FLAG_PGAERR \| FLASH_FLAG_PGPERR \| FLASH_FLAG_PGSERR)`. |
| **4** | **Cấu hình sai dải điện áp VoltageRange gây lỗi `PGPERR`** | Hàm xóa Sector báo lỗi lập trình song song `FLASH_FLAG_PGPERR` (Programming Parallelism Error) và quá trình xóa bị hủy bỏ. | Tham số `VoltageRange` quy định độ rộng dữ liệu song song PSIZE nạp vào `FLASH_CR`. Với kit chạy nguồn $3.3\text{V}$, phải chọn `FLASH_VOLTAGE_RANGE_3` (độ rộng 32-bit). Nếu chọn nhầm `RANGE_1` (nguồn dưới 2.1V) hoặc mạch bị sụt áp dưới ngưỡng cấu hình, mạch bơm điện tích (Charge Pump) không đủ áp và phần cứng kích hoạt `PGPERR`. | Luôn cấu hình chính xác `pEraseInit.VoltageRange = FLASH_VOLTAGE_RANGE_3` cho các hệ thống vi điều khiển STM32F4 hoạt động ở dải nguồn $2.7\text{V} - 3.6\text{V}$. |
| **5** | **Treo hệ thống (Bus Stall) khi ngắt ISR kích hoạt trong lúc xóa Flash** | Hệ thống bị "đơ" hoàn toàn trong 1-2 giây khi đang xóa Sector 7, các giao tiếp truyền thông nối tiếp bị mất byte hoặc Watchdog Timer kích hoạt Reset. | STM32F407 chỉ có 1 khối Flash đơn (Single-Bank). Khi phần cứng đang thực hiện chu kỳ xóa vật lý (High Voltage Erase), toàn bộ bus kết nối Flash (I-Code và D-Code) bị khóa cứng. Mọi ngắt ISR có mã thực thi nằm trong Flash sẽ bị treo cứng ở trạng thái chờ bus (Stall) cho đến khi xóa xong. | Vô hiệu hóa ngắt toàn cục (`__disable_irq()`) trước khi xóa, hoặc di chuyển các hàm phục vụ ngắt quan trọng (Time-critical ISR) lên thực thi trên bộ nhớ RAM (`RAMFUNC` / `__attribute__((section(".data")))`). |
| **6** | **Lỗi căn lề địa chỉ không hợp lệ (Alignment Error - PGAERR)** | Hàm `HAL_FLASH_Program(FLASH_TYPEPROGRAM_WORD, addr, data)` thất bại với mã lỗi `FLASH_FLAG_PGAERR`. | Kiến trúc bus Flash STM32F4 yêu cầu địa chỉ ghi phải được căn lề nghiêm ngặt theo độ rộng dữ liệu: Ghi Word (32-bit) thì địa chỉ phải chia hết cho 4 (`addr % 4 == 0`), Half-word thì chia hết cho 2. Ghi Word vào địa chỉ lẻ như `0x08060001` sẽ vi phạm căn lề phần cứng và kích hoạt `PGAERR`. | Luôn kiểm tra và ép địa chỉ ghi căn lề đúng 4 byte: `addr = addr & ~0x03U`. |
| **7** | **Lỗi khóa chết chip vĩnh viễn (Bricking Chip) với RDP Level 2** | Vi điều khiển không thể nạp lại code được nữa bằng ST-Link, Keil MDK báo lỗi "Target not found" hoặc "Cannot connect to target". Chip hoàn toàn bị cô lập. | Nạp cấu hình Option Bytes chọn mức bảo vệ đọc `RDP Level 2` (`0xCC`). Theo thiết kế bảo mật của ST, Level 2 là chế độ khóa vĩnh viễn (Permanent Chip Lock): vô hiệu hóa toàn bộ giao tiếp JTAG/SWD và chế độ System Bootloader. Không có bất kỳ lệnh phần mềm nào có thể đảo ngược Level 2 về Level 1 hoặc Level 0! | Tuyệt đối không thử nghiệm `RDP Level 2` trong môi trường học tập và phát triển. Chỉ sử dụng `RDP Level 1` (`0x55`) khi cần bảo vệ sở hữu trí tuệ thương mại (vẫn có thể mở khóa về Level 0 bằng cách xóa toàn bộ chip qua ST-Link Utility). |
| **8** | **Không đóng khóa `HAL_FLASH_Lock()` sau khi thao tác** | Vi điều khiển thỉnh thoảng bị lỗi hỏng bộ nhớ chương trình (mã firmware bị sai lệch) sau khi xảy ra sụt nguồn bất ngờ hoặc nhiễu điện từ. | Sau khi ghi dữ liệu xong, thanh ghi `FLASH_CR` bị bỏ ngỏ ở trạng thái mở khóa (`LOCK = 0`). Khi hệ thống sụt áp đột ngột (Brownout), CPU có thể bị nhiễu con trỏ lệnh PC nhảy vào các vùng nhớ rác và vô tình kích hoạt các chu kỳ ghi đè phá hủy firmware. | Luôn luôn đặt lệnh `HAL_FLASH_Lock()` trong khối dọn dẹp kết thúc hoặc sử dụng cấu trúc `try-finally` tương đương để đảm bảo thanh ghi `FLASH_CR` được khóa bảo vệ an toàn 100%. |

---

## 13.10 Bốn bài toán ứng dụng thực tế có mã nguồn hoàn chỉnh
 
 ### 12.10.1 Ứng dụng 1: Bộ đếm số lần khởi động hệ thống (Boot Counter)
Mỗi khi thiết bị được cắm nguồn hoặc nhấn nút Reset, chương trình sẽ tự động đọc số lần khởi động cũ từ Flash, tăng lên $1$ đơn vị và ghi ngược lại vào Sector 7:

```c
uint32_t Update_Boot_Counter(void) {
    uint32_t count = *(__IO uint32_t*)USER_FLASH_ADDR;

    // Nếu ô nhớ đang là 0xFFFFFFFF (vừa xóa hoặc chưa từng ghi)
    if (count == 0xFFFFFFFF) {
        count = 1;
    } else {
        count++;
    }

    // Ghi lại số đếm mới vào Flash (Xóa Sector 7 rồi ghi lại)
    Flash_HAL_WriteData(&count, 1);
    return count;
}
```

---

### 13.10.2 Ứng dụng 2: Lưu trữ cấu hình tham số hệ thống kèm mã kiểm tra Checksum

```c
DeviceConfig_t my_config;

uint32_t Calculate_Checksum(DeviceConfig_t *cfg) {
    return (cfg->magic ^ cfg->version ^ cfg->boot_count ^ (uint32_t)cfg->temp_threshold ^ cfg->baudrate);
}

void Save_System_Settings(void) {
    my_config.magic = CONFIG_MAGIC_HEADER;
    my_config.version = 1;
    my_config.boot_count++;
    my_config.temp_threshold = 45.5f;
    my_config.baudrate = 115200;
    my_config.checksum = Calculate_Checksum(&my_config);

    Flash_HAL_WriteData((uint32_t*)&my_config, sizeof(DeviceConfig_t) / 4);
}

int Load_System_Settings(void) {
    DeviceConfig_t *flash_cfg = (DeviceConfig_t*)USER_FLASH_ADDR;

    // Kiểm tra Magic Header và tính toàn vẹn Checksum
    if (flash_cfg->magic == CONFIG_MAGIC_HEADER) {
        if (flash_cfg->checksum == Calculate_Checksum(flash_cfg)) {
            memcpy(&my_config, flash_cfg, sizeof(DeviceConfig_t));
            return 1; // Tải cấu hình thành công
        }
    }

    // Nếu Flash chưa có cấu hình hợp lệ -> nạp cấu hình mặc định (Factory Default)
    my_config.magic = CONFIG_MAGIC_HEADER;
    my_config.version = 1;
    my_config.boot_count = 0;
    my_config.temp_threshold = 50.0f;
    my_config.baudrate = 115200;
    Save_System_Settings();
    return 0;
}
```

---

### 13.10.3 Ứng dụng 3: Đọc mã định danh duy nhất của chip (Unique Device ID - 96 bit)
Mỗi chip vi điều khiển STM32 xuất xưởng đều được STMicroelectronics khắc laser một mã số nhận dạng duy nhất dài **96-bit (12 bytes)** không bao giờ trùng lặp trên thế giới, nằm cố định tại địa chỉ `0x1FFF 7A10`:

```c
void Print_Chip_UniqueID(void) {
    uint32_t id_word0 = *(__IO uint32_t*)(0x1FFF7A10);
    uint32_t id_word1 = *(__IO uint32_t*)(0x1FFF7A14);
    uint32_t id_word2 = *(__IO uint32_t*)(0x1FFF7A18);

    printf("Chip Unique ID (96-bit): %08lX-%08lX-%08lX\r\n", id_word0, id_word1, id_word2);
}
```

---

### 13.10.4 Ứng dụng 4: Kích hoạt bảo vệ bản quyền Firmware (Readout Protection Level 1)

```c
void Enable_Flash_RDP_Level1(void) {
    FLASH_OBProgramInitTypeDef OBInit;
    HAL_FLASH_OB_Unlock();

    HAL_FLASHEx_OBGetConfig(&OBInit);

    // Nếu chưa ở mức Level 1 (Mức 1 là OB_RDP_LEVEL_1)
    if (OBInit.RDPLevel != OB_RDP_LEVEL_1) {
        OBInit.OptionType = OPTIONBYTE_RDP;
        OBInit.RDPLevel   = OB_RDP_LEVEL_1;

        HAL_FLASHEx_OBProgram(&OBInit);
        HAL_FLASH_OB_Launch(); // Kích hoạt nạp Option Bytes (Tự động System Reset)
    }

    HAL_FLASH_OB_Lock();
}
```

---

## 13.11 Bài thực hành

> [!NOTE]
> Xem [Lab 12A: Lưu cấu hình thiết bị vào Flash nội (mô phỏng EEPROM)](../Thuc_Hanh/Lab_13A_Luu_Tru_Cau_Hinh_Thiet_Bi_Vao_Flash_Noi_Vi_STM32F4.md) để thực hành ghi cấu hình vào Sector 7, sau đó ngắt nguồn và tái khởi động để kiểm tra tính toàn vẹn của dữ liệu.

---

## 13.12 Tổng kết và lỗi thường gặp

### 13.12.1 Các nguyên tắc an toàn công nghiệp khi làm việc với Flash
1. **Tuyệt đối không xóa Flash trong vòng lặp vô hạn:** Với tuổi thọ $10.000$ lần, nếu lập trình sai đưa lệnh xóa Sector vào trong vòng lặp `while(1)`, bộ nhớ Flash sẽ **bị phá hủy và chết cứng vĩnh viễn chỉ sau vài phút chạy thử!**
2. **Kỹ thuật chống mất điện đột ngột (Brownout Protection):** Khi vi điều khiển đang xóa hoặc ghi Flash mà điện áp nguồn $V_{\text{DD}}$ bị tụt đột ngột, cấu trúc ô nhớ sẽ rơi vào trạng thái lơ lửng (nửa dẫn) gây hỏng dữ liệu. Bắt buộc cấu hình khối giám sát nguồn **BOR (Brown-Out Reset)** ở mức cấp 3 ($V_{\text{BOR3}} \approx 2.7\text{ V}$) để cưỡng chế Reset chip ngay khi nguồn yếu.
3. **Luôn kiểm tra căn lề địa chỉ 4-byte:** Khi ghi Word 32-bit, địa chỉ bắt buộc phải có 2 bit cuối bằng 0 (`address & 0x03 == 0`). Nếu ghi vào địa chỉ lẻ, phần cứng sẽ bật cờ lỗi căn lề **`PGAERR` (Programming Alignment Error)** và từ chối ghi.

### 13.12.2 Bảng chẩn đoán lỗi thường gặp (Troubleshooting Table)

| Hiện tượng lỗi | Nguyên nhân gốc rễ | Biện pháp khắc phục chuẩn kỹ thuật |
|:---|:---|:---|
| **Chương trình bị treo cứng tại hàm xóa hoặc ghi Flash** | 1. Chưa mở khóa Flash (`FLASH_CR_LOCK` vẫn bằng 1).<br>2. Quên xóa các cờ lỗi cũ trong `FLASH_SR` trước khi phát lệnh mới. | 1. Nạp đúng chuỗi `KEY1` và `KEY2` vào `FLASH_KEYR`.<br>2. Xóa sạch các cờ lỗi `WRPERR`, `PGAERR`, `PGPERR` bằng cách ghi 1 vào các bit đó. |
| **Ghi dữ liệu thành công nhưng đọc ra thấy giá trị bị sai lệch bit** | Ô nhớ Flash chưa được xóa sạch về `0xFF` trước khi ghi dữ liệu mới. | Phải gọi lệnh **`Flash_Erase_Sector()`** trước khi thực hiện ghi dữ liệu. |
| **Ghi Flash gây kích hoạt ngắt HardFault** | Ghi đè vào các Sector từ 0 đến 4 chứa mã chương trình và bảng Vector ngắt đang hoạt động. | **Chỉ quy hoạch ghi vào Sector 7 (`0x0806 0000`)** nằm an toàn ngoài vùng code. |
| **Cờ lỗi `WRPERR` (Write Protection Error) bật lên 1** | Sector dự định ghi đang bị khóa tính năng chống ghi (WRP) trong Option Bytes. | Mở khóa thanh ghi Option Bytes và tắt cờ bảo vệ chống ghi `nWRP` cho Sector đó. |

---

## 13.13 Câu hỏi ôn tập và bài tập

### 13.13.1 Câu hỏi lý thuyết trọng tâm
1. **Câu 1:** Phân tích nguyên lý vật lý của bộ nhớ NOR Flash: Tại sao dữ liệu sau khi xóa luôn là `0xFF` và quá trình nạp dữ liệu chỉ cho phép biến đổi bit từ $1 \rightarrow 0$?
2. **Câu 2:** Tại sao cấu trúc các Sector của STM32F407 lại được thiết kế không đồng đều (các Sector đầu 16KB, Sector giữa 64KB, các Sector sau 128KB)? Thiết kế này mang lại lợi ích gì trong việc quản lý bộ nhớ?
3. **Câu 3:** Trình bày cơ chế bảo vệ 2 tầng của thanh ghi `FLASH_CR`. Điều gì sẽ xảy ra nếu phần mềm ghi sai chuỗi khóa bí mật `KEY1` hoặc `KEY2` vào thanh ghi `FLASH_KEYR`?
4. **Câu 4:** Giải thích vai trò của 5 chu kỳ chờ (`LATENCY = 5WS`) và cơ chế tăng tốc phần cứng của khối ART Accelerator khi CPU Cortex-M4 chạy ở tần số đỉnh $168\text{ MHz}$.
5. **Câu 5:** Phân biệt 3 cấp độ bảo vệ Readout Protection: RDP Level 0, Level 1 và Level 2. Tại sao sinh viên và kỹ sư tuyệt đối không được kích hoạt Level 2 trong quá trình thực hành thí nghiệm?

### 13.13.2 Bài tập tính toán và Lập trình ứng dụng
1. **Bài tập 1 (Tính toán dung lượng và Sector người dùng):**
   Trên Kit STM32F407VET6 (dung lượng Flash 512 Kbytes):
   - Hãy liệt kê toàn bộ các Sector có trên chip và địa chỉ bắt đầu của từng Sector.
   - Nếu chương trình biên dịch có kích thước mã code là $180\text{ Kbytes}$, hãy xác định mã chương trình này sẽ chiếm dụng từ Sector nào đến Sector nào. Sector nào là an toàn nhất để làm vùng lưu trữ tham số cấu hình người dùng?
2. **Bài tập 2 (Lập trình cấu trúc dữ liệu lưu trữ hiệu chuẩn):**
   Viết cấu trúc dữ liệu `SensorCalibration_t` lưu vào Sector 7 chứa:
   - Hệ số góc $A$ (float) và sai số lệch $B$ (float) của cảm biến nhiệt độ.
   - Số lần hiệu chuẩn (uint32_t).
   - Mã Magic Header `0xDEADBEEF` và mã CRC-16 kiểm tra toàn vẹn.
   Viết hàm đọc và kiểm tra tính hợp lệ của cấu trúc này mỗi khi hệ thống khởi động.
3. **Bài tập 3 (Xây dựng hàm ghi mảng byte linh hoạt):**
   Dựa trên module Bare-metal ở Mục 12.9.2, viết tiếp hàm `Flash_BM_WriteBytes(uint32_t start_addr, const uint8_t *pData, uint32_t byte_count)` cho phép ghi một chuỗi byte có độ dài bất kỳ (tự động gom nhóm thành các Word 32-bit và đệm `0xFF` cho các byte lẻ cuối cùng).

---

## 13.14 Tài liệu tham khảo

1. **STMicroelectronics RM0090 Reference Manual:**
   - *Section 3: Embedded Flash memory interface* — Cấu trúc Sector, ART Accelerator, Latency vs HCLK, bảo vệ RDP/WRP, thanh ghi `FLASH_ACR`, `FLASH_KEYR`, `FLASH_OPTKEYR`, `FLASH_SR`, `FLASH_CR`, `FLASH_OPTCR` (Trang 71–112).
2. **STMicroelectronics Application Note AN3969:**
   - *"EEPROM emulation in STM32F40x/STM32F41x microcontrollers"* — Giải pháp kỹ thuật và thuật toán hoán đổi 2 Sector để tăng tuổi thọ ghi xóa.
3. **STMicroelectronics STM32F407xx Datasheet (DocID022152):**
   - *Section 5.3.11: Flash memory characteristics* — Tuổi thọ chu kỳ xóa/ghi (10.000 cycles), thời gian xóa Sector $t_{\text{ERASE}}$, thời gian lập trình $t_{\text{PROG}}$, và thời gian lưu trữ dữ liệu (Trang 99–101).
4. **ARM Cortex-M4 Devices Generic User Guide (ARM DUI 0553A).**

---

> [!NOTE] **BÀI THỰC HÀNH TIÊU CHUẨN**
> - Xem **[Lab 13A: Lưu trữ tham số cấu hình thiết bị và Mô phỏng EEPROM trên bộ nhớ Flash nội vi STM32F407](../Thuc_Hanh/Lab_13A_Luu_Tru_Cau_Hinh_Thiet_Bi_Vao_Flash_Noi_Vi_STM32F4.md)** để thực hành toàn bộ quy trình thiết kế, nạp kit và kiểm thử tính năng lưu trữ dữ liệu sau khi mất nguồn điện.

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 12: Truyền thông nối tiếp UART và USART](Chuong_12_Truyen_Thong_Noi_Tiep_UART_Va_USART.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md) | [Chương 14: Giao tiếp I2C →](Chuong_14_Giao_Tiep_I2C.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_13 #flash_memory #eeprom_emulation #sector_erase #readout_protection #unique_id #bare_metal #hal
