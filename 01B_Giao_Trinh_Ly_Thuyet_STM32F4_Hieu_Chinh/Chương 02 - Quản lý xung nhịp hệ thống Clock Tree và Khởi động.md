> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Chương%2001%20-%20Kiến%20trúc%20lõi%20ARM%20Cortex-M4%20và%20Bus%20Matrix.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 03: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2003%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

---

# Chương 2: Quản lý xung nhịp hệ thống (Clock Tree) và Khởi động

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!ABSTRACT] **Tóm tắt nội dung chương:**
> Chương này trình bày nguyên lý quản lý và phân phối xung nhịp hệ thống (RCC) cùng quá trình khởi động (Boot) trên vi điều khiển **STM32F407VET6**: cơ chế khóa cổng xung nhịp Clock Gating và công suất tiêu thụ động CMOS; đặc tính 4 nguồn xung nhịp gốc (HSI, HSE, LSI, LSE); phân tích sơ đồ khối Main PLL theo tài liệu RM0090 để thiết lập cấu hình chuẩn (`SYSCLK = 168 MHz`, `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`, `PLL48CK = 48 MHz` từ `HSE = 8 MHz` với `M = 4, N = 168, P = 2, Q = 7`); hệ thống giám sát an toàn xung nhịp CSS; cây phân phối xung nhịp Clock Tree và quy tắc xung nhịp Timer trên APB1/APB2; hệ thống thanh ghi khối RCC; quá trình khởi động phần cứng và mã startup; cấu hình xung nhịp 168 MHz bằng CMSIS thanh ghi và thư viện HAL; cùng kịch bản khảo sát và kiểm chứng thanh ghi xung nhịp trực tiếp trên Debugger.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, sinh viên có khả năng:
> 1. Giải thích được thành phần công suất tiêu thụ động của mạch số CMOS và vai trò thực chất của cơ chế khóa cổng xung nhịp Clock Gating.
> 2. So sánh được đặc tính kỹ thuật, điều kiện sử dụng và phạm vi ứng dụng của bốn nguồn xung nhịp gốc (HSI, HSE, LSI, LSE) trên STM32F407.
> 3. Phân rã và phân tích được sơ đồ khối bộ nhân tần Main PLL theo RM0090; tính toán chính xác các hệ số `M, N, P, Q` để đạt `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`.
> 4. Giải thích được luồng phân phối xung nhịp trên Clock Tree (`SYSCLK`, `HCLK`, `PCLK1`, `PCLK2`) và quy tắc nhân đôi xung nhịp cho các bộ định thời Timer trên bus APB1, APB2.
> 5. Trình bày được cơ chế phát hiện lỗi và phản ứng phần cứng của hệ thống giám sát xung nhịp CSS (Clock Security System), bao gồm chuyển về HSI, báo NMI và kết nối ngõ Break của TIM1/TIM8.
> 6. Tra cứu và xác định được vai trò, ý nghĩa bit của các thanh ghi khối RCC (`RCC_CR`, `RCC_PLLCFGR`, `RCC_CFGR`, `RCC_CIR`, `RCC_AHB1ENR`, `RCC_APB1ENR`, `RCC_APB2ENR`, `RCC_CSR`).
> 7. Phân biệt được giai đoạn phần cứng và giai đoạn phần mềm trong tiến trình khởi động (Boot Sequence), bao gồm 3 chế độ Boot (`BOOT0`/`BOOT1`), ánh xạ bộ nhớ, nạp MSP/PC, `Reset_Handler`, `SystemInit()` và `SystemClock_Config()`.
> 8. Triển khai được trình tự cấu hình xung nhịp 168 MHz (kèm cấu hình nguồn PWR và Flash Latency) bằng cả phương pháp truy cập thanh ghi CMSIS và thư viện HAL; khảo sát, kiểm chứng trực tiếp trạng thái thanh ghi trên Debugger.

> [!NOTE] **Thông số và cơ sở kỹ thuật thống nhất trong chương**
> - **Vi điều khiển:** STM32F407VET6 (thuộc phân họ STM32F405/407 trong tài liệu **RM0090** — cần đối chiếu đúng mục dành cho STM32F405/407, không lấy nhầm thông số của STM32F42x/43x).
> - **Cấu hình xung nhịp chuẩn trên kit thực hành:** `HSE = 8 MHz` *(cần xác nhận đúng thạch anh thực tế trên phiên bản bo mạch đang dùng)*; `M = 4, N = 168, P = 2, Q = 7`; `SYSCLK = 168 MHz`; `HCLK = 168 MHz`; `PCLK1 = 42 MHz`; `PCLK2 = 84 MHz`; `PLL48CK = 48 MHz`.
> - **Kiến thức cần có:** Chương 1 (Kiến trúc lõi Cortex-M4, Bus Matrix AHB/APB, bản đồ bộ nhớ 4 GB và vùng Boot alias) và kiến thức điện tử số cơ bản.

---

> [!NOTE] **Kiến thức tiên quyết, phạm vi và liên kết chương (Buổi 01):**
> - **Kế thừa từ Chương 01:** Cấu trúc Bus Matrix, sự khác biệt giữa trục `AHB` (`HCLK`), `APB1` (`PCLK1`) và `APB2` (`PCLK2`), vùng thanh ghi ngoại vi `0x4000 0000+`.
> - **Phân định độ sâu cho Buổi 01:**
>   - *Kiến thức bắt buộc:* `Clock Gating`, nguồn `HSI/HSE`, `Main PLL`, `SYSCLK` (`168 MHz`), `HCLK` (`168 MHz`), `PCLK1` (`42 MHz`), `PCLK2` (`84 MHz`) và quy tắc nhân đôi `Timer Clock` (`TIM_APB1 = 84 MHz`, `TIM_APB2 = 168 MHz`).
>   - *Kiến thức đọc thêm / Tự học:* Ràng buộc PLL chuyên sâu (Mục 2.3.4), `CSS` (Mục 2.3.5), `MCO`, quy trình Boot chi tiết và phần viết mã thanh ghi (Mục 2.7.2 — đối chiếu lại sau khi học Chương 03).
> - **Chuẩn bị cho chương sau:** Bộ thông số clock chuẩn của chương này (`HSE = 8 MHz`, `HCLK = 168 MHz`, `TIM_APB1 = 84 MHz`, `TIM_APB2 = 168 MHz`) được dùng xuyên suốt Chương 04–10.

## 2.1 Tổng quan hệ thống RCC và cơ chế Clock Gating

Trong kiến trúc vi điều khiển 8-bit cổ điển, toàn bộ hệ thống phần cứng thường vận hành chung trên một nguồn xung nhịp duy nhất từ thạch anh; ngay khi cấp nguồn, xung nhịp lập tức đi vào tất cả các module cùng lúc. Cách tiếp cận này tuy đơn giản nhưng bộc lộ nhược điểm lớn trên các dòng vi điều khiển 32-bit hiệu năng cao nhiều ngoại vi: gây tiêu hao **công suất động** rất lớn và làm chip nóng lên nhanh chóng.

Trong mạch tích hợp số công nghệ CMOS (như STM32F407), phần lớn công suất tiêu thụ động phát sinh tại thời điểm các nút mạch **chuyển đổi trạng thái logic** (từ mức 0 lên mức 1 hoặc ngược lại) dưới tác động của sườn xung nhịp. Công suất tiêu thụ động được biểu diễn gần đúng theo biểu thức:

$$
P_{\text{dynamic}} = \alpha \cdot C \cdot V_{DD}^2 \cdot f
$$

Trong đó:
- `α` (0 ≤ α ≤ 1): Hệ số hoạt động chuyển mạch (Switching Activity Factor), biểu thị tỷ lệ các nút logic thực sự đổi trạng thái trên mỗi chu kỳ xung (không phải mọi cổng logic đều chuyển mạch ở mọi sườn clock).
- `C`: Điện dung tải tương đương của các cổng bán dẫn.
- `V_DD`: Điện áp nguồn cấp của vi điều khiển (thường là 3.3 V trên kit học tập).
- `f`: Tần số xung nhịp kích hoạt mạch logic.

Nếu một khối ngoại vi (như GPIO, USART, Timer hay ADC) liên tục nhận xung nhịp mà chương trình không sử dụng tới, các mạch logic đồng bộ bên trong vẫn tiếp tục chuyển mạch ngầm (α > 0) và gây tiêu hao năng lượng vô ích. Để giải quyết bài toán này, STM32F407 trang bị khối **RCC (Reset and Clock Control)** quản lý phân phối xung nhịp toàn chip kết hợp cơ chế **Khóa cổng xung nhịp (Clock Gating)** giúp chặn xung nhịp vào các ngoại vi chưa dùng.

> [!NOTE] **Lưu ý về bản chất vật lý:**
> Clock Gating làm giảm **công suất tiêu thụ động** nhờ ngăn chuyển mạch bên trong ngoại vi, **không triệt tiêu dòng điện rò tĩnh** của transistor bán dẫn. Dòng rò tĩnh vẫn tồn tại chừng nào miền nguồn của ngoại vi còn được cấp điện.

### 2.1.1 Phân tích cơ chế Clock Gating từ sơ đồ RM0090

Trên sơ đồ gốc **Figure 21 – Clock tree** của tài liệu **RM0090 Rev 21 (trang 218)**, ở ngõ ra mỗi miền bus đều đặt một cổng cho phép xung nhịp mang nhãn **`Clock enable`** hoặc **`Peripheral clock enable`** (Hình 2.1a):

<div align="center">

![Vùng Clock Enable trích từ Figure 21 RM0090](../images/ch02_v2/fig_02_1a_clock_gating.png)

*Hình 2.1a – Các cổng cho phép xung nhịp (Clock enable / Peripheral clock enable) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21 – Clock tree, trang 218).*

</div>

Để làm rõ bản chất hoạt động từ sơ đồ gốc Hình 2.1a, ta tách riêng một nhánh cấp xung ngoại vi và chia thành **4 khối chức năng** đánh số 1–4 trên Hình 2.1b:

<div align="center">

![Sơ đồ khối phân rã cơ chế Clock Gating](../images/ch02_v2/fig_02_1_clock_gating.png)

*Hình 2.1b – Sơ đồ khối chia nhỏ 4 khối chức năng của cơ chế khóa cổng xung nhịp (Clock Gating).*

</div>

#### Nguyên lý từng khối (đối chiếu Hình 2.1a và 2.1b)

- **Khối 1 – Nguồn xung nhịp bus:** Nhận xung từ các bộ chia của RCC và đưa ra trục xung đồng bộ của miền bus tương ứng (`HCLK` cho AHB1/2/3, `PCLK1` cho APB1, `PCLK2` cho APB2).
- **Khối 2 – Thanh ghi điều khiển Clock Enable:** Các thanh ghi `RCC_AHB1ENR`, `RCC_APB1ENR`, `RCC_APB2ENR` lưu bit cho phép (`EN`) riêng cho từng ngoại vi (ví dụ `GPIOAEN` trên AHB1, `TIM2EN` trên APB1, `USART1EN` trên APB2). Sau Reset, mặc định các bit này bằng **0** để tắt xung nhịp ngoại vi.
- **Khối 3 – Mạch cho phép xung nhịp (Clock Gate):** Nhận hai đầu vào là xung bus (Khối 1) và bit `EN` (Khối 2). Khi `EN = 0`, xung nhịp bị chặn; khi `EN = 1`, xung nhịp được dẫn sang ngoại vi. *(Lưu ý: ký hiệu cổng AND trên hình RM0090 mang tính mô hình khái niệm; trong vi mạch thực tế, ST sử dụng phần tử khóa xung tích hợp ICG có chốt đồng bộ để tránh phát sinh xung gai glitch khi bật/tắt.)*
- **Khối 4 – Khối ngoại vi:** Sử dụng xung nhịp sau Khối 3 để vận hành giao diện thanh ghi và mạch logic chức năng bên trong (GPIO, Timer, USART,...).

#### Mối liên hệ giữa các khối và nguyên lý hoạt động tổng thể

Bốn khối phối hợp theo một luồng phụ thuộc chặt chẽ: **Khối 1** luôn sẵn sàng xung nhịp trên trục bus, nhưng **Khối 4** vẫn ngừng hoạt động cho tới khi phần mềm ghi `1` vào bit tương ứng ở **Khối 2** để mở **Khối 3**. Quay lại sơ đồ gốc Hình 2.1a, cơ chế này được nhân bản cho từng nhóm ngoại vi (`HCLK`, `APBx peripheral clocks`, `APBx timer clocks`, `Ethernet PTP`...), cho phép hệ thống chỉ cấp xung đúng cho những ngoại vi đang tham gia ứng dụng.

### 2.1.2 Vận dụng bật xung nhịp ngoại vi và lưu ý kỹ thuật

Ví dụ, để cấu hình chân `PA6` của `GPIOA` (thuộc bus AHB1) làm ngõ ra số, chương trình phải bật bit `GPIOAEN` trong `RCC_AHB1ENR` trước khi ghi `GPIOA->MODER`:

```c
/* Bước 1: Mở Clock Gate cho ngoại vi GPIOA trên bus AHB1 */
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;
(void)RCC->AHB1ENR; /* Đọc lại thanh ghi để đồng bộ trễ bus trước khi truy cập GPIOA */

/* Bước 2: Cấu hình chân PA6 làm ngõ ra (MODER6 = 01) */
GPIOA->MODER &= ~(3U << (2U * 6U));
GPIOA->MODER |=  (1U << (2U * 6U));
```

> [!IMPORTANT] **Hai lưu ý lập trình bắt buộc với Clock Gating:**
> 1. **Luôn bật clock trước khi cấu hình ngoại vi:** Khi clock ngoại vi chưa được bật, hành vi đọc/ghi thanh ghi phụ thuộc vào cấu trúc cầu nối bus và từng ngoại vi (thao tác ghi có thể không có hiệu lực hoặc sinh trạng thái sai lệch) chứ không mặc định luôn gây ngoại lệ `BusFault` trong mọi trường hợp.
> 2. **Trễ đồng bộ bus (RCC Delay):** Lệnh ghi vào thanh ghi RCC cần một khoảng trễ ngắn trên đường ống bus để xung nhịp tới được ngoại vi; lệnh đọc giả `(void)RCC->AHB1ENR;` đảm bảo bước bật clock đã hoàn tất trước lệnh ghi cấu hình ngoại vi kế tiếp.

---

## 2.2 Các nguồn xung nhịp gốc (Clock Sources)

### 2.2.1 Giới thiệu chung

Khối RCC của STM32F407 quản lý bốn nguồn dao động gốc độc lập, phân chia theo hai tiêu chí: **vị trí mạch dao động** (Nội tích hợp trong chip / Ngoại gắn ngoài bo mạch) và **dải tần số làm việc** (Tốc độ cao / Tốc độ thấp):
- **HSI** (*High-Speed Internal*): Bộ dao động RC nội tốc độ cao.
- **HSE** (*High-Speed External*): Bộ dao động thạch anh hoặc xung nhịp ngoài tốc độ cao.
- **LSI** (*Low-Speed Internal*): Bộ dao động RC nội tốc độ thấp.
- **LSE** (*Low-Speed External*): Bộ dao động thạch anh ngoài tốc độ thấp.

### 2.2.2 Phân tích sơ đồ các nguồn xung nhịp

Bốn nguồn dao động gốc của STM32F407 nằm ở phía bên trái sơ đồ gốc **Figure 21 – Clock tree** (Hình 2.2a), trong đó sơ đồ đấu nối phần cứng của hai chế độ nguồn ngoài `HSE` / `LSE` (External clock và Crystal/ceramic resonators) được quy định cụ thể tại **Figure 22** của tài liệu RM0090 (Hình 2.2b):

<div align="center">

![Vùng 4 nguồn xung nhịp gốc trích từ Figure 21 RM0090](../images/ch02_v2/fig_02_2a_clock_sources.png)

*Hình 2.2a – Vị trí bốn nguồn xung nhịp gốc (LSI, LSE, HSI, HSE) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21, trang 218). Lưu ý: khối trên cùng trong bản in RM0090 Rev 21 có lỗi in nhỏ ghi "LSE RC 32 kHz" nhưng nhánh ngõ ra là tín hiệu `LSI` cấp cho `IWDGCLK` và `RTCSEL`.*

</div>

<div align="center">

![Cấu hình phần cứng HSE/LSE từ Figure 22 RM0090](../images/ch02_v2/fig_02_2b_hse_lse_sources.png)

*Hình 2.2b – Sơ đồ cấu hình phần cứng hai chế độ nguồn ngoài HSE/LSE (External clock/Bypass và Crystal/ceramic resonators với tụ tải C_L1, C_L2) trích từ RM0090 Rev 21 (Figure 22, trang 220).*

</div>

Từ hai sơ đồ gốc của RM0090 (Hình 2.2a và 2.2b), ta đơn giản hóa thành **4 khối dao động độc lập** chia theo hai miền tốc độ trên Hình 2.2c để phân tích nguyên lý từng khối:

<div align="center">

![Sơ đồ khối bốn nguồn xung nhịp gốc STM32F407VET6](../images/ch02_v2/fig_02_2_clock_sources.png)

*Hình 2.2c – Sơ đồ khối chia nhỏ bốn nguồn xung nhịp gốc (Khối 1–4) trên STM32F407VET6.*

</div>

Đối chiếu trực tiếp theo số thứ tự Khối 1–4 trên Hình 2.2c:

##### Khối 1 – Bộ dao động nội tốc độ cao HSI
- **Chức năng:** Cung cấp nguồn xung nhịp tốc độ cao độc lập với linh kiện bên ngoài.
- **Cấu tạo & Nguyên lý:** Mạch dao động RC tích hợp trực tiếp trên đế bán dẫn của chip, tần số danh định **16 MHz**. Theo tài liệu RM0090, HSI được hiệu chuẩn tại nhà máy với độ chính xác khoảng 1% ở nhiệt độ môi trường 25 °C, nhưng tần số thực tế vẫn biến thiên theo nhiệt độ và điện áp nguồn `V_DD`.
- **Đầu ra & Thanh ghi:** Cấp xung mặc định cho `SYSCLK` ngay sau khi Reset, có thể làm đầu vào cho Main PLL hoặc nguồn dự phòng khi CSS kích hoạt. Điều khiển bởi bit `HSION` và theo dõi trạng thái qua cờ `HSIRDY` trong `RCC_CR`.

##### Khối 2 – Bộ dao động ngoại tốc độ cao HSE
- **Chức năng:** Cung cấp nguồn xung nhịp tốc độ cao có độ ổn định tốt làm tham chiếu cho hệ thống và Main PLL.
- **Cấu tạo & Nguyên lý:** Làm việc với thạch anh ngoài nối vào hai chân `PH0` (`OSC_IN`) và `PH1` (`OSC_OUT`) ở chế độ dao động thạch anh (dải hỗ trợ 4 MHz – 26 MHz trên STM32F407), hoặc nhận trực tiếp tín hiệu xung vuông ngoài qua chân `OSC_IN` ở chế độ Bypass (`HSEBYP = 1`). Trên đa số kit học tập STM32F407VET6 (F4VE), bo mạch gắn sẵn thạch anh **8 MHz**. Độ chính xác và độ trôi tần số thực tế phụ thuộc vào chất lượng linh kiện thạch anh, tụ tải, thiết kế mạch in và nhiệt độ môi trường.
- **Đầu ra & Thanh ghi:** Cấp tín hiệu cho bộ chọn `SYSCLK`, đầu vào `Main PLL` và bộ giám sát `CSS`. Điều khiển qua bit `HSEON`, `HSEBYP` và theo dõi qua `HSERDY` trong `RCC_CR`.

##### Khối 3 – Bộ dao động nội tốc độ thấp LSI
- **Chức năng:** Tạo xung nhịp tần số thấp tiêu thụ năng lượng nhỏ, hoạt động độc lập với nguồn xung chính.
- **Cấu tạo & Nguyên lý:** Mạch dao động RC nội có tần số danh định khoảng **32 kHz**. Do đặc tính mạch RC nội không hiệu chuẩn chính xác cao, tần số LSI có sai lệch đáng kể (dải rộng theo nhiệt độ và điện áp, cần tra Datasheet STM32F407xx để biết giới hạn min/max).
- **Đầu ra & Thanh ghi:** Cấp xung cho bộ định thời giám sát độc lập **IWDG (Independent Watchdog)** và có thể chọn làm nguồn cho **RTC** trong các cấu hình không đòi hỏi độ chính xác lịch cao. Điều khiển bởi `LSION` và theo dõi qua `LSIRDY` trong `RCC_CSR`.

##### Khối 4 – Bộ dao động ngoại tốc độ thấp LSE
- **Chức năng:** Cung cấp cơ sở thời gian có độ chính xác cao và công suất tiêu thụ rất thấp cho đồng hồ thời gian thực.
- **Cấu tạo & Nguyên lý:** Sử dụng thạch anh ngoài **32.768 kHz** gắn vào hai chân `PC14` (`OSC32_IN`) và `PC15` (`OSC32_OUT`). Giá trị tần số này được chọn vì là lũy thừa bậc 15 của 2:

$$
32\,768\text{ Hz} = 2^{15}\text{ Hz}
$$

Nhờ đó, chỉ cần đi qua 15 tầng chia đôi nhị phân, mạch phần cứng tạo ra đúng xung nhịp 1 Hz (chu kỳ đúng 1 giây) để đếm giờ, phút, giây và lịch trên khối RTC.
- **Đầu ra & Thanh ghi:** Cấp xung chính xác cho khối RTC (và có thể xuất ra chân `MCO1`). Điều khiển qua `LSEON`, `LSERDY` trong thanh ghi `RCC_BDCR` (thuộc miền Backup Domain).

#### Mối liên hệ và hoạt động tổng thể của hệ thống nguồn xung

Bốn nguồn dao động này chia thành hai miền độc lập. Nhóm tốc độ cao (**HSI / HSE**) phục vụ lõi CPU, hệ thống bus và ngoại vi thông qua bộ chọn `SYSCLK` và khối nhân tần `Main PLL` (phân tích chi tiết tại mục 2.3 và 2.4). Nhóm tốc độ thấp (**LSI / LSE**) phục vụ các chức năng giám sát an toàn (`IWDG`) và duy trì thời gian thực (`RTC`), vẫn có thể vận hành khi hệ thống chính đang ở chế độ tiết kiệm năng lượng.

### 2.2.3 Bảng so sánh các nguồn xung nhịp gốc

| Nguồn | Tần số danh định | Loại dao động | Đặc điểm kỹ thuật | Ứng dụng điển hình |
| :---: | :---: | :---: | :--- | :--- |
| **HSI** | 16 MHz | RC nội | Không cần linh kiện ngoài; hiệu chuẩn nhà máy khoảng 1% ở 25 °C, nhưng vẫn thay đổi theo nhiệt độ và điện áp | Xung nhịp mặc định sau Reset; nguồn dự phòng khi bật CSS |
| **HSE** | Theo thạch anh/nguồn ngoài (ví dụ: 8 MHz trên kit F4VE) | Thạch anh ngoài hoặc xung clock ngoài (Bypass) | Độ ổn định và độ chính xác phụ thuộc linh kiện thạch anh và mạch thiết kế, thường tốt hơn HSI | Nguồn tham chiếu cho Main PLL; hệ thống có truyền thông (UART, CAN, USB) |
| **LSI** | Khoảng 32 kHz | RC nội công suất thấp | Sai số lớn hơn nhiều so với LSE do phụ thuộc nhiệt độ và điện áp | Bộ giám sát IWDG; nguồn RTC dự phòng |
| **LSE** | 32.768 kHz | Thạch anh ngoài | Độ ổn định cao, dễ chia nhị phân xuống 1 Hz, tiêu thụ năng lượng rất thấp | Đồng hồ và lịch thời gian thực RTC |

### 2.2.4 Lựa chọn nguồn xung nhịp trong hệ thống

Việc chọn nguồn xung nhịp phụ thuộc trực tiếp vào yêu cầu kỹ thuật của bài toán:
- Chọn **HSI** khi cần khởi động đơn giản, tối giản linh kiện ngoài và ứng dụng không yêu cầu độ chính xác thời gian khắt khe.
- Chọn **HSE** khi hệ thống cần tần số ổn định cao cho Main PLL, đo đạc thời gian chính xác hoặc vận hành các giao tiếp nối tiếp tốc độ cao (USART, CAN, USB).
- Chọn **LSI** cho các khối yêu cầu nguồn độc lập, tiết kiệm năng lượng như IWDG.
- Chọn **LSE** cho ứng dụng RTC cần duy trì đồng hồ chính xác lâu dài.

> [!NOTE] **Quy ước phần cứng của giáo trình:**
> Trong toàn bộ ví dụ cấu hình hệ thống 168 MHz của giáo trình này, ta thống nhất sử dụng nguồn **HSE = 8 MHz** (phù hợp với thạch anh gắn sẵn trên kit STM32F407VET6 phổ biến). Nếu bo mạch thực tế sử dụng thạch anh có tần số khác (ví dụ 12 MHz hoặc 25 MHz), ta bắt buộc phải tính lại bộ hệ số PLL và khai báo lại macro `HSE_VALUE` tương ứng trong dự án.

---

## 2.3 Bộ nhân tần Main PLL và hệ thống giám sát CSS

### 2.3.1 Vai trò của Main PLL

Thạch anh ngoài HSE trên bo mạch học tập có tần số 8 MHz, trong khi vi điều khiển STM32F407 hỗ trợ tần số hệ thống lên tới 168 MHz. Việc dùng trực tiếp thạch anh tần số quá cao ở bên ngoài bo mạch gây khó khăn trong thiết kế mạch in và phát sinh nhiễu điện từ (EMI).

Để tạo ra xung nhịp tần số cao từ nguồn tham chiếu tần số thấp, STM32F407 tích hợp bộ vòng khóa pha **Main PLL (Phase-Locked Loop)**. Main PLL đảm nhiệm hai vai trò song song:
1. Tạo ngõ ra chính **`PLLCLK`** dùng làm nguồn cho xung nhịp hệ thống `SYSCLK` (đạt tới 168 MHz).
2. Tạo ngõ ra phụ **`PLL48CK`** cung cấp miền xung nhịp 48 MHz cho các ngoại vi chuyên dụng như **USB OTG FS**, bộ sinh số ngẫu nhiên **RNG** và giao diện thẻ nhớ **SDIO** *(cần lưu ý giới hạn tần số cụ thể của từng ngoại vi theo RM0090 và Datasheet)*.

### 2.3.2 Phân tích sơ đồ khối Main PLL

Trên sơ đồ gốc **Figure 21 – Clock tree** của RM0090 (trang 218), vùng cấu trúc phần cứng của khối **Main PLL** bao gồm bộ chọn nguồn đầu vào, bộ tiền chia `/M`, lõi `VCO` kết hợp bộ nhân `×N`, và các bộ chia ngõ ra `/P`, `/Q` (Hình 2.3a):

<div align="center">

![Vùng Main PLL trích từ Figure 21 RM0090](../images/ch02_v2/fig_02_3a_main_pll.png)

*Hình 2.3a – Cấu trúc phần cứng khối Main PLL (`/M`, `VCO`, `×N`, `/P`, `/Q`, `PLL48CK`) phỏng theo sơ đồ gốc RM0090 Rev 21 (Figure 21, trang 218).*

</div>

Từ sơ đồ gốc Hình 2.3a, ta chia nhỏ và gán thông số chuẩn của giáo trình (`HSE = 8 MHz`; `M = 4, N = 168, P = 2, Q = 7`) thành **5 khối chức năng** đánh số 1–5 trên Hình 2.3b:

<div align="center">

![Sơ đồ khối Main PLL trên STM32F407 theo RM0090](../images/ch02_v2/fig_02_3_main_pll.png)

*Hình 2.3b – Sơ đồ khối chia nhỏ 5 khối chức năng của Main PLL trên STM32F407 (HSE = 8 MHz; M = 4, N = 168, P = 2, Q = 7).*

</div>

Bám sát đúng cấu trúc trên Hình 2.3a và số thứ tự Khối 1–5 trên Hình 2.3b, ta phân tích nguyên lý từng khối:

##### Khối 1 – Bộ chọn nguồn đầu vào PLL (PLL Source Mux)
- **Chức năng:** Lựa chọn một trong hai nguồn dao động tốc độ cao làm xung nhịp tham chiếu đầu vào cho Main PLL.
- **Đầu vào / Đầu ra:** Nhận hai nguồn `HSI` (16 MHz) và `HSE` (8 MHz); đưa ra một tín hiệu đầu vào `f_PLL_IN` duy nhất.
- **Thanh ghi điều khiển:** Bit `PLLSRC` (bit 22) trong thanh ghi `RCC_PLLCFGR`:
  - `PLLSRC = 0`: Chọn `HSI`.
  - `PLLSRC = 1`: Chọn `HSE` (lựa chọn chuẩn trong giáo trình).

##### Khối 2 – Bộ chia đầu vào M (`PLLM`)
- **Chức năng:** Chia tần số xung nhịp đầu vào `f_PLL_IN` xuống dải tần số hợp lệ của ngõ vào VCO (`f_VCO_IN`).
- **Thanh ghi điều khiển:** Trường bit `PLLM[5:0]` trong `RCC_PLLCFGR` (giá trị hợp lệ từ 2 đến 63).
- **Quan hệ tần số:**

$$
f_{\text{VCO-IN}} = \frac{f_{\text{PLL-IN}}}{M}
$$

- **Tính toán ví dụ:** Với `HSE = 8 MHz` và chọn `M = 4`, ta có `f_VCO_IN = 8 MHz / 4 = 2 MHz`.

##### Khối 3 – Bộ dao động điều khiển VCO và hệ số nhân N (`PLLN`)
- **Chức năng:** Tạo tín hiệu dao động nội bộ tần số cao `f_VCO_OUT` theo bội số nguyên `N` của tần số đầu vào `f_VCO_IN`.
- **Thanh ghi điều khiển:** Trường bit `PLLN[8:0]` (bits `[14:6]`) trong `RCC_PLLCFGR` (dải hợp lệ từ 50 đến 432 theo RM0090 cho STM32F405/407).
- **Quan hệ tần số:**

$$
f_{\text{VCO-OUT}} = f_{\text{VCO-IN}} \times N
$$

- **Tính toán ví dụ:** Với `f_VCO_IN = 2 MHz` và chọn `N = 168`, ta có `f_VCO_OUT = 2 MHz × 168 = 336 MHz`.

##### Khối 4 – Bộ chia ngõ ra chính P (`PLLP`)
- **Chức năng:** Hạ tần số cao `f_VCO_OUT` xuống tần số xung nhịp hệ thống `PLLCLK` để đưa đến bộ chuyển mạch `SYSCLK`.
- **Thanh ghi điều khiển:** Trường bit `PLLP[1:0]` (bits `[17:16]`) trong `RCC_PLLCFGR` hỗ trợ 4 mức chia: `00` (chia 2), `01` (chia 4), `10` (chia 6), `11` (chia 8).
- **Quan hệ tần số:**

$$
f_{\text{PLLCLK}} = \frac{f_{\text{VCO-OUT}}}{P}
$$

- **Tính toán ví dụ:** Với `P = 2`, ta đạt `f_PLLCLK = 336 MHz / 2 = 168 MHz`.

##### Khối 5 – Bộ chia ngõ ra phụ Q (`PLLQ`)
- **Chức năng:** Trích xuất một nhánh độc lập từ `f_VCO_OUT` để tạo miền xung nhịp 48 MHz (`PLL48CK`) cấp cho USB OTG FS, RNG và SDIO.
- **Thanh ghi điều khiển:** Trường bit `PLLQ[3:0]` (bits `[27:24]`) trong `RCC_PLLCFGR` (giá trị hợp lệ từ 2 đến 15).
- **Quan hệ tần số:**

$$
f_{\text{PLL48CK}} = \frac{f_{\text{VCO-OUT}}}{Q}
$$

- **Tính toán ví dụ:** Với `Q = 7`, ta đạt `f_PLL48CK = 336 MHz / 7 = 48 MHz`.

### 2.3.3 Mối liên hệ giữa các khối và nguyên lý hoạt động tổng thể

Năm khối chức năng trên liên kết thành một chuỗi xử lý tần số nối tiếp rồi phân nhánh ở tầng ngõ ra:

```text
[HSE = 8 MHz]
     │
     ▼
[Khối 1: Mux (PLLSRC = 1)]
     │
     ▼
[Khối 2: Chia M = 4]   ──► f_VCO_IN  = 2 MHz
     │
     ▼
[Khối 3: VCO × N = 168]──► f_VCO_OUT = 336 MHz
     │
     ├──► [Khối 4: Chia P = 2] ──► PLLCLK  = 168 MHz (cấp cho SYSCLK)
     │
     └──► [Khối 5: Chia Q = 7] ──► PLL48CK = 48 MHz  (USB OTG FS / RNG / SDIO)
```

Theo trình tự thực tế:
1. Thạch anh ngoài HSE tạo tín hiệu tham chiếu 8 MHz.
2. Bộ chọn nguồn (`PLLSRC = 1`) đưa tín hiệu HSE vào đầu vào Main PLL.
3. Bộ chia `M = 4` hạ 8 MHz xuống 2 MHz trước khi đưa vào VCO.
4. Khối VCO nhân tần theo hệ số `N = 168` để tạo tần số trung gian 336 MHz.
5. Tín hiệu 336 MHz được phân làm hai nhánh độc lập: nhánh `P = 2` tạo 168 MHz cấp cho hệ thống (`PLLCLK`), còn nhánh `Q = 7` tạo đúng 48 MHz cấp cho miền `PLL48CK`.

### 2.3.4 Điều kiện ràng buộc cấu hình Main PLL theo RM0090 *(Đọc thêm / Tra cứu)*

Khi thiết kế bộ tham số PLL trên STM32F407, ngoài việc đạt đúng tần số mong muốn ở ngõ ra, ta **bắt buộc** phải kiểm tra toàn bộ các ràng buộc phần cứng theo tài liệu **RM0090 Rev 21 (Chương 7, Mục 7.3.2 – `RCC_PLLCFGR`)**:

| Tham số / Đại lượng | Giới hạn cho phép (STM32F407) | Giá trị chọn (HSE = 8 MHz) | Kết quả kiểm chứng |
| :---: | :---: | :---: | :--- |
| **Hệ số `M`** (`PLLM`) | `2 ≤ M ≤ 63` | `4` | Hợp lệ |
| **Tần số `f_VCO_IN`** | `1 MHz ≤ f_VCO_IN ≤ 2 MHz` | — | `8 / 4 = 2 MHz` *(nằm trong giới hạn kỹ thuật)* |
| **Hệ số `N`** (`PLLN`) | `50 ≤ N ≤ 432` | `168` | Hợp lệ |
| **Tần số `f_VCO_OUT`** | `192 MHz ≤ f_VCO_OUT ≤ 432 MHz` | — | `2 × 168 = 336 MHz` *(nằm trong dải hợp lệ)* |
| **Hệ số `P`** (`PLLP`) | `2, 4, 6, 8` | `2` (`00`) | `f_PLLCLK = 336 / 2 = 168 MHz ≤ 168 MHz` |
| **Hệ số `Q`** (`PLLQ`) | `2 ≤ Q ≤ 15` | `7` | `f_PLL48CK = 336 / 7 = 48 MHz` |

Giá trị `f_VCO_IN = 2 MHz` được lựa chọn trong ví dụ cấu hình chuẩn này và thỏa mãn giới hạn tần số đầu vào VCO theo tài liệu kỹ thuật RM0090. Như vậy, bộ tham số **`M = 4, N = 168, P = 2, Q = 7`** hoàn toàn phù hợp cho cấu hình `HSE = 8 MHz` để đạt đồng thời `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`.

### 2.3.5 Hệ thống giám sát an toàn xung nhịp (Clock Security System – CSS) *(Đọc thêm / Mở rộng)*

Trong môi trường công nghiệp hoặc hệ thống điều khiển quan trọng, bộ dao động thạch anh ngoài HSE có thể gặp sự cố phần cứng (đứt mạch, hỏng thạch anh, mất dao động). STM32F407 tích hợp cơ chế phần cứng **Clock Security System (CSS)** nhằm phát hiện sự cố mất xung HSE và hỗ trợ chuyển hệ thống về nguồn xung dự phòng.

#### Phân rã các khối chức năng và nguyên lý từng khối

<div align="center">

![Sơ đồ khối hệ thống giám sát an toàn xung nhịp CSS](../images/ch02_v2/fig_02_4_css.png)

*Hình 2.4 – Sơ đồ khối nguyên lý hoạt động của hệ thống giám sát an toàn xung nhịp (CSS) trên STM32F407.*

</div>

Đối chiếu với các khối đánh số 1–4 trên Hình 2.4:

##### Khối 1 – Nguồn dao động HSE
Cung cấp xung nhịp ngoài cho hệ thống trực tiếp hoặc qua đầu vào Main PLL.

##### Khối 2 – Mạch giám sát CSS
Được kích hoạt bằng bit `CSSON` (bit 19) trong `RCC_CR`. Mạch chỉ bắt đầu theo dõi hoạt động của HSE sau khi nguồn HSE đã vượt qua giai đoạn khởi động ổn định.

##### Khối 3 – Khối chuyển đổi nguồn clock tự động
Khi phát hiện sự cố HSE, phần cứng tự động vô hiệu hóa HSE. Nếu HSE đang được sử dụng trực tiếp làm `SYSCLK` hoặc làm nguồn đầu vào cho Main PLL đang cấp `SYSCLK`, phần cứng lập tức chuyển `SYSCLK` về nguồn nội **HSI (16 MHz)** để lõi CPU không bị treo cứng.

##### Khối 4 – Khối báo sự kiện và bảo vệ công suất
- Dựng cờ ngắt `CSSF` trong thanh ghi `RCC_CIR` và phát yêu cầu ngắt không thể che chắn **NMI (Non-Maskable Interrupt, Exception #2)** tới lõi Cortex-M4 để CPU thực thi `NMI_Handler()`.
- Đồng thời, theo tài liệu **RM0090**, sự kiện lỗi clock của CSS còn được nối tới **ngõ vào Break của hai Timer điều khiển nâng cao TIM1 và TIM8**, giúp phần cứng lập tức đưa các ngõ ra PWM điều khiển động cơ/bộ biến đổi công suất về trạng thái an toàn.

#### Nguyên lý hoạt động tổng thể và xử lý phần mềm

Khi kích hoạt CSS (`RCC->CR |= RCC_CR_CSSON;`), nếu sự cố HSE xảy ra, phần cứng tự động chuyển hệ thống về chạy ở HSI 16 MHz, dựng cờ `CSSF` và gọi `NMI_Handler()`. Phần mềm kiểm tra nguyên nhân, xóa cờ `CSSF` (qua bit `CSSC` trong `RCC_CIR`, hoặc qua hàm HAL) và thực hiện thao tác cảnh báo/an toàn:

```c
void NMI_Handler(void)
{
    if (__HAL_RCC_GET_IT(RCC_IT_CSS) != RESET) {
        HAL_RCC_NMI_IRQHandler(); /* Xóa cờ CSSF và gọi HAL_RCC_CSSCallback() */
    }
}
```

> [!WARNING] **Lưu ý kỹ thuật khi xử lý trong ngữ cảnh NMI:**
> - Cần kiểm tra chính xác tên macro/API theo phiên bản thư viện STM32CubeF4 HAL đang dùng trong dự án.
> - Do **NMI** có mức ưu tiên cố định cao hơn mọi ngắt ngoại vi thông thường, mã nguồn bên trong `NMI_Handler()` và `HAL_RCC_CSSCallback()` phải thật **ngắn gọn và an toàn** (ví dụ: đặt cờ trạng thái lỗi, kích hoạt đèn/còi cảnh báo qua thanh ghi GPIO hoặc đưa các chân chấp hành về mức an toàn). **Không nên** thực hiện các thao tác tốn thời gian hoặc phức tạp như xóa/ghi Flash hay gọi các hàm HAL phụ thuộc SysTick ngay bên trong NMI. Sau khi hệ thống chuyển về HSI 16 MHz, phần mềm ứng dụng cần cập nhật lại thông tin tần số (`SystemCoreClockUpdate()`) và điều chỉnh lại các ngoại vi phụ thuộc clock (UART, Timer) nếu muốn tiếp tục vận hành ở chế độ dự phòng.

---

## 2.4 Cây phân phối xung nhịp (Clock Tree)

### 2.4.1 Vai trò của cây phân phối xung nhịp

Mặc dù Main PLL tạo ra nguồn xung nhịp 168 MHz, không phải mọi khối trong STM32F407 đều hoạt động ở cùng một tần số. Mỗi bus và nhóm ngoại vi có giới hạn tần số vật lý riêng (bus APB1 tối đa 42 MHz, bus APB2 tối đa 84 MHz). Do đó, khối RCC sử dụng hệ thống bộ chuyển mạch và bộ chia tần số phân tầng gọi là **Clock Tree** để phân phối xung nhịp đúng miền và đúng giới hạn cho từng khối chức năng.

### 2.4.2 Phân tích sơ đồ Clock Tree

Trước hết, ta quan sát **sơ đồ gốc toàn cảnh Cây phân phối xung nhịp** dành riêng cho phân họ **STM32F405xx/07xx và STM32F415xx/17xx** trong tài liệu chính hãng **RM0090 Rev 21 (Figure 21, trang 218)** trên Hình 2.5a:

<div align="center">

![Sơ đồ gốc toàn cảnh Figure 21 Clock tree từ RM0090](../images/ch02_v2/fig_02_5a_clock_tree_full.png)

*Hình 2.5a – Sơ đồ gốc toàn cảnh Cây phân phối xung nhịp (Clock tree) cho STM32F405xx/07xx (SYSCLK tối đa 168 MHz) trích từ RM0090 Rev 21 (Figure 21, trang 218).*

</div>

Vì sơ đồ gốc Hình 2.5a tích hợp đồng thời nhiều nhánh ngoại vi chuyên biệt (PLLI2S, Ethernet MAC, USB HS ULPI...), để nắm chắc trục phân phối chính của hệ thống, ta **chia nhỏ và đơn giản hóa** nhánh trung tâm thành **5 khối phân phối chính** cùng khối phụ trợ MCO1/MCO2 trên Hình 2.5b:

<div align="center">

![Sơ đồ khối phân rã Cây phân phối xung nhịp STM32F407](../images/ch02_v2/fig_02_5_clock_tree_blocks.png)

*Hình 2.5b – Sơ đồ khối chia nhỏ 5 khối phân phối chính (Khối 1–5) và khối phụ trợ MCO1/MCO2 từ sơ đồ gốc Hình 2.5a.*

</div>

#### Bước 1 & 2: Phân rã sơ đồ thành các khối chức năng và nguyên lý từng khối

Đối chiếu trực tiếp theo số thứ tự Khối 1–5 trên Hình 2.5b với từng bộ chuyển mạch và bộ chia trên sơ đồ gốc Hình 2.5a:

##### Khối 1 – Bộ chuyển mạch chọn nguồn hệ thống (System Clock Switch – `SW`/`SWS`)
- **Chức năng:** Lựa chọn nguồn tạo xung nhịp chính `SYSCLK` cho toàn hệ thống.
- **Đầu vào / Đầu ra:** Nhận 3 nguồn tốc độ cao (`HSI`, `HSE`, `PLLCLK`); xuất ra đường xung nhịp `SYSCLK`.
- **Thanh ghi điều khiển:** Trường bit `SW[1:0]` (yêu cầu chuyển mạch) và `SWS[1:0]` (trạng thái phần cứng xác nhận) trong thanh ghi `RCC_CFGR`:

| Mã bit `SW[1:0]` / `SWS[1:0]` | Nguồn `SYSCLK` được chọn |
| :---: | :--- |
| `00` | `HSI` (16 MHz) |
| `01` | `HSE` (8 MHz trên kit) |
| `10` | `PLLCLK` (168 MHz — lựa chọn chuẩn) |
| `11` | Không sử dụng (Reserved) |

##### Khối 2 – Bộ chia AHB (`AHB Prescaler` – `HPRE`)
- **Chức năng:** Chia tần số `SYSCLK` để tạo xung nhịp trục chính `HCLK`.
- **Đầu ra & Miền cấp xung:** `HCLK` cấp cho miền AHB (lõi xử lý Cortex-M4, hệ thống bộ nhớ Flash/SRAM, các bộ DMA1/DMA2, các cổng GPIO trên AHB1 và đầu vào bộ định thời SysTick qua nhánh `/1` hoặc `/8`).
- **Thanh ghi điều khiển:** Trường bit `HPRE[3:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
HCLK = \frac{SYSCLK}{\text{AHB Prescaler}}
$$

Với hệ số chia bằng 1, ta có `HCLK = 168 MHz / 1 = 168 MHz`.

##### Khối 3 – Bộ chia APB1 (`APB1 Prescaler` – `PPRE1`)
- **Chức năng:** Hạ tần số `HCLK` xuống mức không vượt quá giới hạn tối đa **42 MHz** của bus ngoại vi tốc độ thấp APB1.
- **Đầu ra & Ngoại vi:** `PCLK1` cấp xung cho các ngoại vi thuộc APB1 như TIM2–TIM7, TIM12–TIM14, USART2–USART3, UART4–UART5, SPI2–SPI3, I2C1–I2C3, CAN1–CAN2, DAC, PWR, WWDG.
- **Thanh ghi điều khiển:** Trường bit `PPRE1[2:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
PCLK1 = \frac{HCLK}{\text{APB1 Prescaler}}
$$

Khi `HCLK = 168 MHz`, ta chọn hệ số chia **4** (`101`) để đạt `PCLK1 = 168 MHz / 4 = 42 MHz`.

##### Khối 4 – Bộ chia APB2 (`APB2 Prescaler` – `PPRE2`)
- **Chức năng:** Hạ tần số `HCLK` xuống mức không vượt quá giới hạn tối đa **84 MHz** của bus ngoại vi tốc độ cao APB2.
- **Đầu ra & Ngoại vi:** `PCLK2` cấp xung cho các ngoại vi thuộc APB2 như TIM1, TIM8–TIM11, USART1, USART6, SPI1, ADC1–ADC3, SYSCFG, SDIO.
- **Thanh ghi điều khiển:** Trường bit `PPRE2[2:0]` trong `RCC_CFGR`.
- **Quan hệ tần số:**

$$
PCLK2 = \frac{HCLK}{\text{APB2 Prescaler}}
$$

Khi `HCLK = 168 MHz`, ta chọn hệ số chia **2** (`100`) để đạt `PCLK2 = 168 MHz / 2 = 84 MHz`.

##### Khối 5 – Mạch tạo xung nhịp cho Timer (`Timer Clock Multiplier`)
- **Chức năng:** Cấp xung nhịp đếm (`TIMxCLK`) riêng cho các bộ định thời nằm trên hai bus APB1 và APB2.
- **Nguyên lý phần cứng (theo RM0090):** Tần số cấp cho Timer phụ thuộc vào giá trị của bộ chia APB tương ứng:
  - Nếu `APB Prescaler = 1`: `TIMxCLK = PCLKx`.
  - Nếu `APB Prescaler > 1`: `TIMxCLK = 2 × PCLKx`.
- **Ý nghĩa kỹ thuật:** Cơ chế này giúp các Timer vẫn đạt độ phân giải thời gian cao ngay cả khi bus APB đã phải chia tần số xuống mức thấp hơn. Do đó, trong lập trình tính toán Timer, **không được mặc định lấy trực tiếp `PCLK1` hay `PCLK2` làm tần số clock Timer** mà phải kiểm tra hệ số chia APB.

##### Khối phụ trợ – Ngõ xuất xung kiểm tra (`MCO1` và `MCO2`)
- `MCO1` (chân `PA8`) cho phép đưa xung `HSI`, `LSE`, `HSE` hoặc `PLL` qua bộ chia `MCO1PRE` (chia 1–5) ra chân vật lý.
- `MCO2` (chân `PC9`) cho phép đưa xung `SYSCLK`, `PLLI2S`, `HSE` hoặc `PLL` qua bộ chia `MCO2PRE` (chia 1–5) ra chân vật lý. Hai chân này là công cụ trực tiếp để đo kiểm tần số xung nhịp thực tế bằng Oscilloscope hoặc Logic Analyzer.

#### Bước 3 & 4: Mối liên hệ giữa các tầng và luồng xung nhịp tổng thể

Khi ghép lại 5 khối đã phân tích ở trên lên sơ đồ gốc RM0090 (Hình 2.5a) và đối chiếu trực tiếp trên công cụ cấu hình đồ họa **STM32CubeMX** (Hình 2.5c), ta thu được luồng phân phối xung nhịp hoàn chỉnh từ nguồn thạch anh ngoài `HSE = 8 MHz`:

<div align="center">

![Cấu hình Cây xung nhịp chuẩn trên STM32CubeMX](../images/ch02/fig_029.png)

*Hình 2.5c – Đối chiếu cấu hình Cây phân phối xung nhịp 168 MHz thực tế trên giao diện STM32CubeMX (lưu ý: nhánh `/Q` cần đặt bằng `/7` để đạt đúng `48 MHz` khi bật USB/RNG/SDIO).*

</div>

```text
HSE (8 MHz) ──► Main PLL (M=4, N=168, P=2, Q=7)
                    ├──► PLL48CK = 48 MHz (USB OTG FS, RNG, SDIO)
                    └──► PLLCLK  = 168 MHz ──► SW[1:0]=10 ──► SYSCLK = 168 MHz
                                                                  │
                                                           [AHB Prescaler /1]
                                                                  ▼
                                                            HCLK = 168 MHz
                                                    (CPU, Flash, SRAM, DMA, GPIO)
                                                                  │
                                 ┌────────────────────────────────┴────────────────┐
                          [APB1 Prescaler /4]                              [APB2 Prescaler /2]
                                 ▼                                                 ▼
                          PCLK1 = 42 MHz                                    PCLK2 = 84 MHz
                     (I2C, USART2/3, DAC...)                        (USART1/6, SPI1, ADC, SYSCFG)
                                 │ (PPRE1 = 4 > 1 → ×2)                            │ (PPRE2 = 2 > 1 → ×2)
                                 ▼                                                 ▼
                        TIM_APB1 = 84 MHz                                 TIM_APB2 = 168 MHz
                        (TIM2–TIM7, TIM12–14)                             (TIM1, TIM8–TIM11)
```

#### Bảng tổng hợp các miền xung nhịp chuẩn của giáo trình

| Miền xung nhịp | Ký hiệu | Công thức / Điều kiện | Tần số chuẩn |
| :--- | :---: | :--- | :---: |
| Thạch anh ngoài | `HSE` | Linh kiện gắn sẵn trên kit F4VE | **8 MHz** |
| Ngõ vào VCO | `f_VCO_IN` | `HSE / M = 8 / 4` | **2 MHz** |
| Ngõ ra VCO | `f_VCO_OUT` | `f_VCO_IN × N = 2 × 168` | **336 MHz** |
| Xung nhịp hệ thống chính | `SYSCLK` | `f_VCO_OUT / P = 336 / 2` | **168 MHz** |
| Xung nhịp bus AHB | `HCLK` | `SYSCLK / 1` | **168 MHz** |
| Xung nhịp bus APB1 | `PCLK1` | `HCLK / 4` (giới hạn ≤ 42 MHz) | **42 MHz** |
| Xung nhịp Timer thuộc APB1 | `TIM_APB1` | `2 × PCLK1` (do `PPRE1 = 4 > 1`) | **84 MHz** |
| Xung nhịp bus APB2 | `PCLK2` | `HCLK / 2` (giới hạn ≤ 84 MHz) | **84 MHz** |
| Xung nhịp Timer thuộc APB2 | `TIM_APB2` | `2 × PCLK2` (do `PPRE2 = 2 > 1`) | **168 MHz** |
| Xung nhịp nhánh phụ 48 MHz | `PLL48CK` | `f_VCO_OUT / Q = 336 / 7` | **48 MHz** |

> [!TIP] **Bài kiểm tra tự tính bắt buộc (ngay tại Buổi 01):**
> Không nhìn lại bảng trên, hãy tự tính từng bước từ `HSE = 8 MHz` (`M = 4`, `N = 168`, `P = 2`, `AHB /1`, `APB1 /4`, `APB2 /2`) để ra `SYSCLK`, `HCLK`, `PCLK1`, `PCLK2`, `TIM_APB1`, `TIM_APB2`, sau đó trả lời: **Vì sao `TIM_APB1 = 84 MHz` (khác `PCLK1 = 42 MHz`) và `TIM_APB2 = 168 MHz` (khác `PCLK2 = 84 MHz`)? Nếu đổi `APB1 Prescaler = /1` (giả sử `HCLK = 42 MHz`), khi đó `TIM_APB1` bằng bao nhiêu?**

---

## 2.5 Các thanh ghi điều khiển khối RCC

Theo bản đồ bộ nhớ của STM32F407 (RM0090), toàn bộ thanh ghi của khối RCC nằm trên miền AHB1 tại địa chỉ cơ sở **`RCC_BASE = 0x40023800UL`**. Mỗi thanh ghi gắn liền với một khối chức năng cụ thể trong sơ đồ Clock Tree đã phân tích ở các mục trước.

### 2.5.1 Bảng tổng hợp các thanh ghi RCC cốt lõi

| Tên thanh ghi | Offset | Địa chỉ tuyệt đối | Chức năng điều khiển |
| :--- | :---: | :---: | :--- |
| `RCC_CR` | `0x00` | `0x40023800` | Bật/tắt HSI, HSE, PLL, CSS và đọc cờ trạng thái sẵn sàng (`RDY`) |
| `RCC_PLLCFGR` | `0x04` | `0x40023804` | Cấu hình nguồn đầu vào `PLLSRC` và các hệ số `PLLM`, `PLLN`, `PLLP`, `PLLQ` |
| `RCC_CFGR` | `0x08` | `0x40023808` | Chọn nguồn `SYSCLK` (`SW`/`SWS`), thiết lập bộ chia AHB/APB và cấu hình MCO1/MCO2 |
| `RCC_CIR` | `0x0C` | `0x4002380C` | Điều khiển ngắt, đọc và xóa các cờ sự kiện clock (kể cả cờ `CSSF`/`CSSC`) |
| `RCC_AHB1ENR` | `0x30` | `0x40023830` | Cho phép xung nhịp (Clock Gating) cho các ngoại vi miền AHB1 |
| `RCC_APB1ENR` | `0x40` | `0x40023840` | Cho phép xung nhịp cho các ngoại vi miền APB1 |
| `RCC_APB2ENR` | `0x44` | `0x40023844` | Cho phép xung nhịp cho các ngoại vi miền APB2 |
| `RCC_CSR` | `0x74` | `0x40023874` | Điều khiển LSI (`LSION`/`LSIRDY`) và chứa các cờ nguyên nhân Reset |

### 2.5.2 Thanh ghi `RCC_CR` (Offset `0x00`)

Thanh ghi `RCC_CR` điều khiển bật/tắt các nguồn dao động tốc độ cao, khối Main PLL và hệ thống CSS:

| Vị trí bit | Tên bit | Kiểu truy cập | Chức năng |
| :---: | :---: | :---: | :--- |
| 0 | `HSION` | R/W | Bật/tắt dao động nội HSI 16 MHz (`1` = bật; mặc định `1` sau Reset) |
| 1 | `HSIRDY` | R | Cờ phần cứng báo HSI đã ổn định (`1` = sẵn sàng) |
| 16 | `HSEON` | R/W | Bật/tắt dao động ngoài HSE (`1` = bật) |
| 17 | `HSERDY` | R | Cờ phần cứng báo HSE đã dao động ổn định (`1` = sẵn sàng) |
| 18 | `HSEBYP` | R/W | Chọn chế độ Bypass cho HSE (`0` = dùng thạch anh; `1` = cấp xung clock ngoài vào `OSC_IN`) |
| 19 | `CSSON` | R/W | Kích hoạt hệ thống giám sát an toàn xung nhịp CSS (`1` = bật) |
| 24 | `PLLON` | R/W | Bật/tắt bộ nhân tần Main PLL (`1` = bật) |
| 25 | `PLLRDY` | R | Cờ phần cứng báo Main PLL đã khóa pha ổn định (`1` = sẵn sàng) |

> [!NOTE] **Phân biệt bit điều khiển (`ON`) và bit trạng thái (`RDY`):**
> Ghi `1` vào bit `HSEON` hoặc `PLLON` chỉ mới là **yêu cầu khởi động** mạch dao động/khóa pha. Do mạch vật lý cần thời gian ổn định, phần mềm bắt buộc phải kiểm tra cờ phần cứng `HSERDY` hoặc `PLLRDY` lên mức `1` trước khi chuyển sang bước cấu hình tiếp theo.

### 2.5.3 Thanh ghi `RCC_PLLCFGR` (Offset `0x04`)

Thanh ghi `RCC_PLLCFGR` định nghĩa toàn bộ cấu trúc tham số của Main PLL (chỉ được phép thay đổi khi Main PLL đang tắt, tức `PLLON = 0`):

| Trường bit | Tên trường | Giá trị hợp lệ | Vai trò trong sơ đồ Main PLL |
| :---: | :---: | :---: | :--- |
| `[5:0]` | `PLLM` | 2 – 63 | Hệ số chia đầu vào `M` |
| `[14:6]` | `PLLN` | 50 – 432 | Hệ số nhân VCO `N` |
| `[17:16]` | `PLLP` | `00`(/2), `01`(/4), `10`(/6), `11`(/8) | Hệ số chia ngõ ra chính `P` |
| `[22]` | `PLLSRC` | `0` (HSI), `1` (HSE) | Chọn nguồn đầu vào cho Main PLL |
| `[27:24]` | `PLLQ` | 2 – 15 | Hệ số chia ngõ ra phụ 48 MHz `Q` |

Với cấu hình chuẩn của giáo trình (`HSE = 8 MHz`, `M = 4`, `N = 168`, `P = 2` ứng với mã `00`, `PLLSRC = 1`, `Q = 7`), lệnh gán thanh ghi là:

```c
RCC->PLLCFGR = (4U << 0)      /* PLLM[5:0]   = 4   (0x00000004) */
             | (168U << 6)    /* PLLN[8:0]   = 168 (0x00002A00) */
             | (0U << 16)     /* PLLP[1:0]   = 00  -> chia P = 2 */
             | (1U << 22)     /* PLLSRC      = 1   -> chọn HSE (0x00400000) */
             | (7U << 24);    /* PLLQ[3:0]   = 7   (0x07000000) */
```

Cộng từng trường bit lại, giá trị thập lục phân chính xác của thanh ghi đối với cấu hình **`M = 4`** là **`RCC_PLLCFGR = 0x07402A04`**.

*(Lưu ý: Nếu đổi thạch anh sang 12 MHz và dùng `M = 6` như trong Bài tập 1 mục 2.10, giá trị thanh ghi sẽ là `0x07402A06`; không được nhầm lẫn giữa hai trường hợp `M = 4` và `M = 6`.)*

### 2.5.4 Thanh ghi `RCC_CFGR` (Offset `0x08`)

Thanh ghi `RCC_CFGR` điều khiển bộ chuyển mạch `SYSCLK`, ba bộ chia bus và hai ngõ xuất xung `MCO1/MCO2`:

| Trường bit | Tên trường | Chức năng |
| :---: | :---: | :--- |
| `[1:0]` | `SW` | Yêu cầu lựa chọn nguồn `SYSCLK` (`00`: HSI, `01`: HSE, `10`: PLLCLK) |
| `[3:2]` | `SWS` | Trạng thái phản hồi phần cứng cho biết nguồn `SYSCLK` đang thực sự hoạt động |
| `[7:4]` | `HPRE` | Thiết lập hệ số chia bus AHB (`0xxx`: chia 1; `1000`: chia 2; ...) |
| `[12:10]` | `PPRE1` | Thiết lập hệ số chia bus APB1 (`101`: chia 4) |
| `[15:13]` | `PPRE2` | Thiết lập hệ số chia bus APB2 (`100`: chia 2) |
| `[26:24]` | `MCO1PRE` | Bộ chia tần số cho ngõ ra kiểm tra `MCO1` (`PA8`) |
| `[29:27]` | `MCO2PRE` | Bộ chia tần số cho ngõ ra kiểm tra `MCO2` (`PC9`) |

Do `SW` là trường điều khiển còn `SWS` là trường trạng thái phản hồi, sau khi yêu cầu chuyển `SYSCLK` sang `PLLCLK`, phần mềm cần chờ `SWS` xác nhận:

```c
RCC->CFGR &= ~RCC_CFGR_SW;
RCC->CFGR |= RCC_CFGR_SW_PLL;
while ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {
    /* Chờ phần cứng xác nhận SYSCLK đã chuyển sang PLLCLK */
}
```

### 2.5.5 Các thanh ghi cấp xung nhịp ngoại vi (`AHB1ENR`, `APB1ENR`, `APB2ENR`)

Ba thanh ghi này trực tiếp điều khiển các cổng Clock Gating cho từng ngoại vi. Ví dụ cấp xung nhịp để sử dụng cổng `GPIOA` và bộ truyền thông `USART1`:

```c
RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;   /* Bật xung cho GPIOA trên AHB1 */
RCC->APB2ENR |= RCC_APB2ENR_USART1EN;  /* Bật xung cho USART1 trên APB2 */
```

> [!NOTE] **Phân biệt cấp clock ngoại vi và cấu hình chân GPIO:**
> Việc bật clock cho một ngoại vi (ví dụ `USART1`) **không tự động** cấu hình các chân vật lý tương ứng (`PA9`, `PA10`) sang chế độ chức năng thay thế. Ta vẫn phải bật clock cho cổng GPIO chứa chân đó (`GPIOAEN`), thiết lập chế độ `Alternate Function` và chọn đúng mã ánh xạ (ví dụ `AF7` cho `USART1`).

---

## 2.6 Quá trình khởi động của STM32F407 (Boot Sequence)

### 2.6.1 Giới thiệu

Khởi động (Boot) là chuỗi thao tác phần cứng và phần mềm đưa vi điều khiển từ trạng thái Reset cho tới khi thực thi lệnh đầu tiên trong hàm `main()`. Quá trình này gồm hai giai đoạn tách biệt:
- **Giai đoạn phần cứng (Hardware Boot):** Do mạch điện tử tích hợp trong STM32F407 và lõi Cortex-M4 tự động thực hiện ngay khi thoát Reset (lấy mẫu chân BOOT, ánh xạ bộ nhớ, nạp thanh ghi `MSP` và `PC`).
- **Giai đoạn phần mềm (Software Startup):** Do mã hợp ngữ và mã C khởi tạo (`Reset_Handler`, `SystemInit()`, khởi tạo vùng nhớ C runtime) thực hiện trước khi nhảy vào `main()`.

### 2.6.2 Phân tích sơ đồ khởi động

Theo tài liệu **RM0090 Rev 21**, mạch phần cứng tạo tín hiệu Reset hệ thống (tổng hợp từ chân `NRST`, `WWDG`, `IWDG`, `Power reset`, `Software reset`...) được mô tả tại **Figure 20** (Hình 2.6a), kết hợp với mạch chọn mức logic trên hai chân `BOOT0` và `BOOT1` (`PB2`) bên ngoài (Hình 2.6b):

<div align="center">

![Sơ đồ mạch Reset gốc từ Figure 20 RM0090](../images/ch02_v2/fig_02_6a_reset_circuit.png)

*Hình 2.6a – Sơ đồ gốc mạch tạo tín hiệu Reset hệ thống trên STM32F405xx/07xx trích từ RM0090 Rev 21 (Figure 20, trang 216).*

</div>

<div align="center">

![Sơ đồ mạch nguyên lý cấu hình chân BOOT](../images/ch02/fig_028.png)

*Hình 2.6b – Sơ đồ mạch nguyên lý cấu hình các chân lựa chọn chế độ khởi động BOOT0 và BOOT1 trên STM32.*

</div>

Để theo dõi trọn vẹn trình tự từ lúc mạch Reset (Hình 2.6a) giải phóng lõi xử lý và chốt chân BOOT (Hình 2.6b) cho đến khi thực thi lệnh đầu tiên trong `main()`, ta chia nhỏ toàn bộ tiến trình thành **5 khối chức năng liên tiếp** trên Hình 2.6c:

<div align="center">

![Sơ đồ khối 5 giai đoạn khởi động Boot Sequence STM32F407](../images/ch02_v2/fig_02_6_boot_sequence.png)

*Hình 2.6c – Sơ đồ khối chia nhỏ 5 giai đoạn khởi động phần cứng (Hardware Boot) và phần mềm (Startup) trên STM32F407.*

</div>

Đối chiếu trực tiếp theo số thứ tự Khối 1–5 trên Hình 2.6c:

##### Khối 1 – Mạch Reset và chốt trạng thái chân BOOT
- **Chức năng:** Giữ hệ thống ổn định trong lúc cấp nguồn và xác định nguồn bộ nhớ dùng để khởi động.
- **Nguyên lý:** Khi nguồn `V_DD` ổn định và tín hiệu `NRST` thoát khỏi trạng thái Reset, phần cứng lấy mẫu mức điện áp trên hai chân **`BOOT0`** và **`BOOT1`** (chân `PB2` trên STM32F407).

##### Khối 2 – Bộ ánh xạ vùng nhớ (Memory Remap / Boot Aliasing)
- **Chức năng:** Ánh xạ vùng nhớ khởi động đã chọn vào dải địa chỉ gốc `0x00000000` mà lõi Cortex-M4 mặc định truy xuất sau Reset.
- **Lưu ý:** Cần phân biệt rõ **địa chỉ Boot alias `0x00000000`** với **địa chỉ vật lý thực của Main Flash là `0x08000000`**. Khi khởi động từ Main Flash, hai địa chỉ này cùng trỏ về đầu bộ nhớ Flash.

##### Khối 3 – Bảng Vector khởi động (Vector Table)
- **Chức năng:** Cung cấp hai thông số phần cứng tối thiểu để lõi ARM Cortex-M4 bắt đầu chạy lệnh:
  - Word 32-bit đầu tiên (`0x00000000`): Giá trị khởi tạo cho con trỏ ngăn xếp chính **MSP (Main Stack Pointer)**.
  - Word 32-bit thứ hai (`0x00000004`): Địa chỉ của trình xử lý **`Reset_Handler`** nạp vào thanh ghi con trỏ lệnh **PC (Program Counter)**.

##### Khối 4 – Trình xử lý `Reset_Handler` (File Startup)
- **Chức năng:** Điểm vào phần mềm đầu tiên nằm trong tệp startup (ví dụ `startup_stm32f407xx.s`), chịu trách nhiệm điều phối các bước chuẩn bị phần cứng cơ bản và môi trường ngôn ngữ C.

##### Khối 5 – Khởi tạo hệ thống và môi trường thực thi C
- **Chức năng:** Gọi hàm `SystemInit()`, sao chép biến toàn cục có giá trị khởi tạo (`.data`) từ Flash sang SRAM, xóa vùng biến chưa khởi tạo (`.bss`) về 0, khởi tạo thư viện C runtime và chuyển quyền điều khiển vào `main()`.

### 2.6.3 Trình tự hoạt động tổng thể của quá trình khởi động

```text
[1. Nguồn ổn định, nhả NRST] ──► [2. Lấy mẫu BOOT0 & BOOT1 (PB2)]
                                                │
                                                ▼
[4. Nạp MSP từ 0x00000000] ◄── [3. Ánh xạ vùng nhớ về 0x00000000]
            │
            ▼
[5. Nạp PC từ 0x00000004]  ──► [6. Thực thi Reset_Handler]
                                                │
                                                ▼
[8. Nhảy vào hàm main()]   ◄── [7. Gọi SystemInit() & Khởi tạo .data/.bss]
```

**Phân biệt rạch ròi vai trò của `SystemInit()` và `SystemClock_Config()`:**
- **`SystemInit()`:** Được gọi từ `Reset_Handler` trong giai đoạn startup (trước khi vào `main()`). Công việc cụ thể bên trong `SystemInit()` phụ thuộc vào phiên bản tệp `system_stm32f4xx.c` và cấu hình dự án (thông thường cấu hình bật FPU qua `SCB->CPACR`, đưa cấu hình RCC về trạng thái mặc định ban đầu và thiết lập thanh ghi `SCB->VTOR` nếu được định nghĩa). Do đó, không nên khẳng định cứng rằng `SystemInit()` trong mọi dự án luôn chỉ làm một tập thao tác cố định; cần đối chiếu trực tiếp file `system_stm32f4xx.c` của dự án đang biên dịch.
- **`SystemClock_Config()`:** Là hàm do chương trình ứng dụng gọi ngay đầu hàm `main()` để chủ động thiết lập cây xung nhịp mục tiêu (ví dụ HSE 8 MHz → PLL 168 MHz) và cấu hình Flash Latency.
- Tương tự, thứ tự chi tiết giữa lời gọi `SystemInit()`, thao tác sao chép `.data`, xóa `.bss` và gọi `__main` / `__libc_init_array` phụ thuộc vào trình biên dịch (ARMCC/Keil MDK hay GCC/STM32CubeIDE) và tệp startup sử dụng. Trong cấu trúc startup phổ biến của STM32CubeF4, `SystemInit()` được gọi trước khi khởi tạo `.data`/`.bss` và gọi vào `main()`.

### 2.6.4 Bảng 3 chế độ khởi động trên STM32F407

| Chân `BOOT0` | Chân `BOOT1` (`PB2`) | Vùng nhớ khởi động được ánh xạ vào `0x00000000` | Mục đích sử dụng |
| :---: | :---: | :--- | :--- |
| `0` | `X` *(bất kỳ)* | **Main Flash memory** (`0x08000000`) | Chế độ vận hành bình thường: chạy chương trình người dùng lưu trong Flash |
| `1` | `0` | **System Memory** (`0x1FFF0000`) | Chạy Bootloader gốc của STMicroelectronics (nạp firmware qua UART/USB DFU/CAN) |
| `1` | `1` | **Embedded SRAM** (`0x20000000`) | Khởi động trực tiếp từ SRAM nội (phục vụ gỡ lỗi đặc biệt) |

*(Trên bo mạch thực hành, cần kiểm tra đúng vị trí jumper hoặc mạch kéo trở `BOOT0`/`BOOT1` theo sơ đồ nguyên lý của phiên bản kit đang dùng.)*

---

## 2.7 Cấu hình xung nhịp hệ thống 168 MHz

### 2.7.1 Cấu hình độ trễ truy xuất bộ nhớ Flash (`Flash Latency`)

Khi tăng tần số hoạt động của lõi CPU lên cao, thời gian truy cập vật lý của bộ nhớ Flash nội vi cần được đồng bộ với chu kỳ xung nhịp CPU bằng cách chèn thêm các chu kỳ chờ (**Wait States** – `LATENCY`). Số chu kỳ chờ tối thiểu phụ thuộc đồng thời vào **tần số CPU (`HCLK`)** và **dải điện áp nguồn cấp `V_DD`**, phải tra cứu trực tiếp theo **Bảng quan hệ Flash Wait States trong tài liệu RM0090 (Mục 3.5.1)** thay vì giả định một ngưỡng tần số cố định cho mọi điều kiện nguồn.

Đối với STM32F407 vận hành ở tần số **168 MHz** trong dải điện áp chuẩn **2.7 V – 3.6 V**, tài liệu RM0090 yêu cầu cấu hình tối thiểu **5 Wait States (`LATENCY = 5`)** *trước khi* chuyển `SYSCLK` lên 168 MHz.

Các trường bit chính của thanh ghi `FLASH_ACR` (Flash Access Control Register):

| Vị trí bit | Tên bit | Chức năng |
| :---: | :---: | :--- |
| `[3:0]` | `LATENCY` | Thiết lập số chu kỳ chờ đọc Flash (`0000` = 0WS đến `0101` = 5WS,...) |
| `8` | `PRFTEN` | Cho phép bộ đệm nạp lệnh trước (Prefetch Buffer) |
| `9` | `ICEN` | Cho phép bộ nhớ đệm lệnh (Instruction Cache) |
| `10` | `DCEN` | Cho phép bộ nhớ đệm dữ liệu (Data Cache) |

```c
FLASH->ACR = FLASH_ACR_ICEN
           | FLASH_ACR_DCEN
           | FLASH_ACR_PRFTEN
           | FLASH_ACR_LATENCY_5WS;
```

> [!IMPORTANT] **Phân biệt `LATENCY` và cơ chế tăng tốc (Prefetch / Cache):**
> - `LATENCY` là yêu cầu bắt buộc về mặt thời gian truy cập vật lý để đảm bảo CPU đọc đúng mã lệnh từ Flash ở tần số cao.
> - `PRFTEN`, `ICEN`, `DCEN` (khối ART Accelerator) là các cơ chế tối ưu hóa hiệu năng nhằm giảm suy hao tốc độ do chu kỳ chờ gây ra; chúng **không thay thế** được yêu cầu cấu hình `LATENCY`.

### 2.7.2 Cấu hình bằng CMSIS truy cập thanh ghi (Bare-Metal)

> [!TIP] **Gợi ý trình tự đọc cùng Chương 03:**
> Đoạn mã dưới đây sử dụng toán tử con trỏ cấu trúc (`RCC->CR`), phép toán bit (`|=`, `&= ~`) và mặt nạ bit của **CMSIS-Device** (`stm32f407xx.h`). Sinh viên mới tiếp cận C nhúng nên đọc phần nguyên lý Clock Tree (Mục 2.1–2.6) ở chương này, sau đó ôn tập **Chương 03** (Mục 3.5–3.10) rồi quay lại phân tích chi tiết từng dòng mã của Mục 2.7.2 và kiểm chứng trên Debugger.

Đoạn mã dưới đây minh họa trình tự cấu hình cây xung nhịp chuẩn **168 MHz** từ **HSE 8 MHz** thông qua các định nghĩa thanh ghi chuẩn CMSIS-Device (`stm32f4xx.h`):

```c
#include "stm32f4xx.h"

#define CLK_TIMEOUT 500000UL /* Số vòng lặp chờ tối đa cho các cờ trạng thái */

/**
 * @brief  Cấu hình xung nhịp 168 MHz từ HSE 8 MHz bằng thanh ghi CMSIS
 *         SYSCLK = 168 MHz, HCLK = 168 MHz, PCLK1 = 42 MHz, PCLK2 = 84 MHz, PLL48CK = 48 MHz
 * @retval 0: thành công
 *         1: lỗi khởi động HSE
 *         2: lỗi xác nhận Flash Latency
 *         3: lỗi khóa pha Main PLL
 *         4: lỗi chuyển mạch SYSCLK sang PLL
 */
uint32_t SystemClock_Config_BareMetal(void)
{
    uint32_t timeout;

    /* Bước 1: Bật xung nhịp cho khối điều khiển nguồn PWR */
    RCC->APB1ENR |= RCC_APB1ENR_PWREN;
    (void)RCC->APB1ENR; /* Đồng bộ trễ bus sau khi bật clock */

    /* Bước 2: Chọn Voltage Scale 1 (đáp ứng điều kiện nguồn cho 168 MHz) */
    PWR->CR |= PWR_CR_VOS;

    /* Bước 3: Bật HSE và chờ cờ HSERDY xác nhận ổn định */
    RCC->CR |= RCC_CR_HSEON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_HSERDY) == 0U) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CR & RCC_CR_HSERDY) == 0U) {
        RCC->CR &= ~RCC_CR_HSEON;
        return 1U;
    }

    /* Bước 4: Cấu hình Flash Latency (5WS) và ART Accelerator TRƯỚC khi tăng SYSCLK */
    FLASH->ACR = FLASH_ACR_ICEN
               | FLASH_ACR_DCEN
               | FLASH_ACR_PRFTEN
               | FLASH_ACR_LATENCY_5WS;
    if ((FLASH->ACR & FLASH_ACR_LATENCY) != FLASH_ACR_LATENCY_5WS) {
        return 2U;
    }

    /* Bước 5: Cấu hình bộ chia các trục bus AHB (/1), APB1 (/4), APB2 (/2) */
    RCC->CFGR &= ~(RCC_CFGR_HPRE | RCC_CFGR_PPRE1 | RCC_CFGR_PPRE2);
    RCC->CFGR |= RCC_CFGR_HPRE_DIV1;
    RCC->CFGR |= RCC_CFGR_PPRE1_DIV4;
    RCC->CFGR |= RCC_CFGR_PPRE2_DIV2;

    /* Bước 6: Cấu hình Main PLL (HSE = 8 MHz; M=4, N=168, P=2 [00], Q=7) -> 0x07402A04 */
    RCC->PLLCFGR = (4U << RCC_PLLCFGR_PLLM_Pos)
                 | (168U << RCC_PLLCFGR_PLLN_Pos)
                 | (0U << RCC_PLLCFGR_PLLP_Pos)
                 | RCC_PLLCFGR_PLLSRC_HSE
                 | (7U << RCC_PLLCFGR_PLLQ_Pos);

    /* Bước 7: Bật Main PLL và chờ cờ PLLRDY xác nhận khóa pha */
    RCC->CR |= RCC_CR_PLLON;
    timeout = CLK_TIMEOUT;
    while (((RCC->CR & RCC_CR_PLLRDY) == 0U) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CR & RCC_CR_PLLRDY) == 0U) {
        RCC->CR &= ~RCC_CR_PLLON;
        return 3U;
    }

    /* Bước 8: Bật hệ thống giám sát xung nhịp CSS (cần đi kèm NMI_Handler phù hợp) */
    RCC->CR |= RCC_CR_CSSON;

    /* Bước 9: Chuyển nguồn SYSCLK sang PLLCLK và chờ cờ SWS xác nhận */
    RCC->CFGR &= ~RCC_CFGR_SW;
    RCC->CFGR |= RCC_CFGR_SW_PLL;
    timeout = CLK_TIMEOUT;
    while (((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) && (timeout > 0U)) {
        timeout--;
    }
    if ((RCC->CFGR & RCC_CFGR_SWS) != RCC_CFGR_SWS_PLL) {
        return 4U;
    }

    /* Bước 10: Cập nhật biến SystemCoreClock của CMSIS theo thanh ghi phần cứng thực tế */
    SystemCoreClockUpdate();
    return 0U;
}
```

#### Giải thích trình tự cấu hình 10 bước

| Bước | Công việc thực hiện | Mối liên hệ phần cứng & Ý nghĩa kỹ thuật |
| :---: | :--- | :--- |
| **1** | Cấp clock khối PWR (`PWREN`) | Mở Clock Gating trên APB1 để cho phép ghi thanh ghi `PWR->CR` |
| **2** | Chọn Voltage Scale 1 (`PWR_CR_VOS`) | Đáp ứng điều kiện mức điện áp điều áp nội cho phép chạy 168 MHz |
| **3** | Bật `HSEON`, chờ `HSERDY` | Đảm bảo xung nhịp tham chiếu 8 MHz đã ổn định trước khi dùng |
| **4** | Cấu hình `FLASH->ACR` (5WS) | Thiết lập độ trễ truy xuất Flash **trước** khi tăng tần số CPU |
| **5** | Đặt `HPRE`, `PPRE1`, `PPRE2` | Bảo đảm tần số APB1 (≤ 42 MHz) và APB2 (≤ 84 MHz) không bị vượt ngưỡng khi chuyển sang 168 MHz |
| **6** | Ghi `RCC->PLLCFGR` | Nạp bộ tham số `M=4, N=168, P=2, Q=7` và nguồn `HSE` khi PLL đang tắt |
| **7** | Bật `PLLON`, chờ `PLLRDY` | Khởi động VCO và chờ vòng khóa pha ổn định ở 336 MHz / 168 MHz |
| **8** | Bật `CSSON` | Kích hoạt cơ chế phần cứng giám sát lỗi mất xung HSE |
| **9** | Ghi `SW = PLL`, chờ `SWS = PLL` | Đưa hệ thống chuyển sang vận hành ở `SYSCLK = 168 MHz` |
| **10** | Gọi `SystemCoreClockUpdate()` | Đọc ngược thanh ghi RCC thực tế để đồng bộ biến toàn cục `SystemCoreClock` của CMSIS |

> [!NOTE] **Các lưu ý kỹ thuật quan trọng đối với đoạn mã mẫu:**
> - **Ghi toàn bộ thanh ghi so với Đọc–Sửa–Ghi:** Tại Bước 4 (`FLASH->ACR = ...`), phép gán ghi đè toàn bộ thanh ghi phù hợp trong ngữ cảnh khởi tạo mới ngay sau Reset. Trong các hàm driver tổng quát chỉ muốn thay đổi một phần cấu hình, cần dùng thao tác xóa mặt nạ rồi đặt bit (`MODIFY_REG` hoặc `&= ~mask; |= val;`) để bảo toàn các bit khác.
> - **Xử lý mã lỗi trả về:** Hàm mẫu trả về mã `1..4` khi HSE không khởi động, Flash Latency chưa xác nhận, PLL không khóa pha hoặc chuyển mạch `SYSCLK` thất bại. Trong ứng dụng thực tế, `main()` cần kiểm tra giá trị trả về (ví dụ giữ hệ thống chạy tạm bằng HSI `16 MHz` và bật đèn cảnh báo thay vì bỏ qua lỗi).
> - **Bản chất `CLK_TIMEOUT`:** Hằng số này là **số vòng lặp đếm của CPU**, không phải thời gian tuyệt đối tính theo microgiây hay miligiây.
> - **Đồng bộ `SystemCoreClockUpdate()`:** Đọc ngược thanh ghi RCC thực tế để cập nhật `SystemCoreClock` an toàn hơn so với gán cứng `168000000U`, giúp phát hiện ngay sai lệch nếu PLL không khóa.

Khi bật giám sát xung nhịp `CSSON` (Bước 8), nếu thạch anh ngoài HSE bị hỏng hoặc mất dao động, phần cứng tự động chuyển `SYSCLK` về **HSI (`16 MHz`)** và phát ngắt không thể che chắn **NMI**. Chương trình cần triển khai `NMI_Handler()` để xóa cờ `CSSF`, cập nhật lại tần số hệ thống và thông báo cấu hình lại các ngoại vi phụ thuộc clock (SysTick, UART, Timer):

```c
volatile uint8_t g_hse_clock_fault = 0U;

void NMI_Handler(void) {
    if ((RCC->CIR & RCC_CIR_CSSF) != 0U) {
        RCC->CIR |= RCC_CIR_CSSC;        /* Xóa cờ ngắt lỗi xung nhịp CSS */
        SystemCoreClockUpdate();         /* Cập nhật SystemCoreClock về 16 MHz (HSI) */
        g_hse_clock_fault = 1U;          /* Báo vòng lặp chính cấu hình lại SysTick/UART/Timer */
    }
}
```

### 2.7.3 Cấu hình bằng thư viện HAL (STM32CubeMX)

Trong thư viện STM32Cube HAL, quá trình cấu hình xung nhịp được phân tách rõ ràng thành hai bước chính:
1. **`HAL_RCC_OscConfig()`:** Cấu hình các bộ dao động gốc (HSI, HSE, LSI, LSE) và khối Main PLL.
2. **`HAL_RCC_ClockConfig()`:** Cấu hình chuyển mạch `SYSCLK`, các bộ chia bus (`AHB`, `APB1`, `APB2`), đồng thời thiết lập `Flash Latency` theo đúng trình tự an toàn và cập nhật lại SysTick time-base.

```c
#include "stm32f4xx_hal.h"

void SystemClock_Config(void)
{
    RCC_OscInitTypeDef RCC_OscInitStruct = {0};
    RCC_ClkInitTypeDef RCC_ClkInitStruct = {0};

    /* 1. Bật clock PWR và chọn Voltage Scale 1 */
    __HAL_RCC_PWR_CLK_ENABLE();
    __HAL_PWR_VOLTAGESCALING_CONFIG(PWR_REGULATOR_VOLTAGE_SCALE1);

    /* 2. Cấu hình nguồn dao động HSE và bộ nhân tần Main PLL */
    RCC_OscInitStruct.OscillatorType = RCC_OSCILLATORTYPE_HSE;
    RCC_OscInitStruct.HSEState       = RCC_HSE_ON;
    RCC_OscInitStruct.PLL.PLLState   = RCC_PLL_ON;
    RCC_OscInitStruct.PLL.PLLSource  = RCC_PLLSOURCE_HSE;
    RCC_OscInitStruct.PLL.PLLM       = 4;
    RCC_OscInitStruct.PLL.PLLN       = 168;
    RCC_OscInitStruct.PLL.PLLP       = RCC_PLLP_DIV2;
    RCC_OscInitStruct.PLL.PLLQ       = 7;
    if (HAL_RCC_OscConfig(&RCC_OscInitStruct) != HAL_OK) {
        Error_Handler();
    }

    /* 3. Cấu hình nguồn SYSCLK, các bộ chia bus và Flash Latency 5WS */
    RCC_ClkInitStruct.ClockType      = RCC_CLOCKTYPE_SYSCLK | RCC_CLOCKTYPE_HCLK
                                     | RCC_CLOCKTYPE_PCLK1  | RCC_CLOCKTYPE_PCLK2;
    RCC_ClkInitStruct.SYSCLKSource   = RCC_SYSCLKSOURCE_PLLCLK;
    RCC_ClkInitStruct.AHBCLKDivider  = RCC_SYSCLK_DIV1;
    RCC_ClkInitStruct.APB1CLKDivider = RCC_HCLK_DIV4;
    RCC_ClkInitStruct.APB2CLKDivider = RCC_HCLK_DIV2;
    if (HAL_RCC_ClockConfig(&RCC_ClkInitStruct, FLASH_LATENCY_5) != HAL_OK) {
        Error_Handler();
    }

    /* 4. Bật hệ thống giám sát CSS (phải đi kèm NMI_Handler và callback an toàn) */
    HAL_RCC_EnableCSS();
}
```

*(Lưu ý: Lời gọi `HAL_RCC_EnableCSS()` chỉ kích hoạt mạch phát hiện phần cứng; để tạo thành cơ chế bảo vệ hoàn chỉnh, ứng dụng phải hiện thực đúng `NMI_Handler()` gọi `HAL_RCC_NMI_IRQHandler()` và viết hàm `HAL_RCC_CSSCallback()` ngắn gọn, an toàn.)*

### 2.7.4 Hai cấu trúc cấu hình RCC trong thư viện HAL

Điểm cốt lõi cần nắm khi đọc mã HAL là hai cấu trúc này giải quyết **hai nhiệm vụ tách biệt**: một cấu trúc quản lý việc *tạo nguồn dao động*, cấu trúc còn lại quản lý việc *phân phối xung nhịp tới các miền bus*.

#### Cấu trúc `RCC_OscInitTypeDef` (và cấu trúc con `RCC_PLLInitTypeDef`)

| Thành phần (`RCC_OscInitTypeDef`) | Chức năng |
| :--- | :--- |
| `OscillatorType` | Chọn các nguồn dao động cần cấu hình (`HSE`, `HSI`, `LSE`, `LSI`) |
| `HSEState` / `HSIState` / `LSEState` / `LSIState` | Thiết lập trạng thái bật, tắt hoặc chế độ Bypass cho từng nguồn |
| `HSICalibrationValue` | Giá trị hiệu chuẩn tinh cho HSI (`RCC_HSICALIBRATION_DEFAULT`) |
| `PLL` (`RCC_PLLInitTypeDef`) | Chứa 6 tham số cấu hình Main PLL: `PLLState`, `PLLSource`, `PLLM`, `PLLN`, `PLLP`, `PLLQ` |

#### Cấu trúc `RCC_ClkInitTypeDef`

| Thành phần (`RCC_ClkInitTypeDef`) | Chức năng |
| :--- | :--- |
| `ClockType` | Chỉ định những miền xung nhịp sẽ được cập nhật (`SYSCLK`, `HCLK`, `PCLK1`, `PCLK2`) |
| `SYSCLKSource` | Chọn nguồn cho `SYSCLK` (`HSI`, `HSE` hoặc `PLLCLK`) |
| `AHBCLKDivider` | Chọn hệ số chia cho bus AHB (`HPRE`) |
| `APB1CLKDivider` | Chọn hệ số chia cho bus APB1 (`PPRE1`) |
| `APB2CLKDivider` | Chọn hệ số chia cho bus APB2 (`PPRE2`) |

### 2.7.5 Các hàm HAL RCC thường dùng trong giáo trình

Bảng 2.1 tổng hợp các hàm API phổ biến nhất của phân hệ `HAL_RCC` được sử dụng xuyên suốt học phần:

| Hàm API HAL | Chức năng chính | Tương đương mức thanh ghi | Lưu ý kỹ thuật |
| :--- | :--- | :--- | :--- |
| `HAL_RCC_OscConfig()` | Cấu hình các nguồn dao động gốc và Main PLL | Ghi `RCC_CR`, `RCC_PLLCFGR`, chờ các cờ `RDY` | Luôn kiểm tra giá trị trả về `HAL_StatusTypeDef` |
| `HAL_RCC_ClockConfig()` | Cấu hình `SYSCLK`, bộ chia AHB/APB và Flash Latency | Ghi `FLASH_ACR`, `RCC_CFGR`, chờ `SWS` | Thực hiện đúng trình tự tăng/giảm Latency và cập nhật lại SysTick |
| `HAL_RCC_DeInit()` | Đưa cấu hình xung nhịp chính về trạng thái mặc định HSI | Bật HSI, chuyển `SW` về HSI, tắt HSE/PLL | Chỉ khôi phục cấu hình clock chính, không Reset toàn bộ ngoại vi |
| `HAL_RCC_GetSysClockFreq()` | Tính và trả về tần số `SYSCLK` hiện tại (Hz) | Đọc `SWS` và `RCC_PLLCFGR` | Phụ thuộc độ chính xác của macro `HSE_VALUE`, `HSI_VALUE` |
| `HAL_RCC_GetHCLKFreq()` | Trả về tần số bus AHB (`HCLK`, Hz) | Tính từ `SYSCLK` và `HPRE` | Kiểm tra tần số miền AHB |
| `HAL_RCC_GetPCLK1Freq()` | Trả về tần số bus APB1 (`PCLK1`, Hz) | Tính từ `HCLK` và `PPRE1` | **Không** phải tần số Timer APB1 trong mọi trường hợp (cần xét quy tắc × 2) |
| `HAL_RCC_GetPCLK2Freq()` | Trả về tần số bus APB2 (`PCLK2`, Hz) | Tính từ `HCLK` và `PPRE2` | **Không** phải tần số Timer APB2 trong mọi trường hợp (cần xét quy tắc × 2) |
| `HAL_RCC_MCOConfig()` | Xuất tín hiệu xung nhịp ra chân `MCO1` (`PA8`) / `MCO2` (`PC9`) | Ghi trường `MCO1/2` và `MCO1/2PRE` trong `RCC_CFGR` | Công cụ trực tiếp để đo kiểm xung nhịp bằng Oscilloscope |
| `HAL_RCC_EnableCSS()` | Kích hoạt giám sát an toàn CSS | Đặt bit `CSSON` trong `RCC_CR` | Phải đi kèm trình xử lý `NMI_Handler()` |
| `HAL_RCC_DisableCSS()` | Tắt giám sát CSS | Xóa bit `CSSON` trong `RCC_CR` | Chỉ thay đổi theo điều kiện phần cứng cho phép |
| `HAL_RCC_NMI_IRQHandler()` | Xử lý cờ sự kiện CSS trong ngắt NMI | Kiểm tra `CSSF`, xóa qua `CSSC`, gọi callback | Đặt bên trong `NMI_Handler()` |
| `HAL_RCC_CSSCallback()` | Hàm callback khi phát hiện sự cố HSE | Gọi từ `HAL_RCC_NMI_IRQHandler()` | Chỉ viết xử lý ngắn gọn, an toàn trong ngữ cảnh NMI |

### 2.7.6 Các macro RCC thông dụng

| Nhóm chức năng | Macro tiêu biểu | Tác động phần cứng |
| :--- | :--- | :--- |
| **Clock GPIO (AHB1)** | `__HAL_RCC_GPIOA_CLK_ENABLE()` | Bật bit `GPIOAEN` trong `RCC_AHB1ENR` (kèm đọc đồng bộ bus) |
| **Clock DMA (AHB1)** | `__HAL_RCC_DMA1_CLK_ENABLE()`, `__HAL_RCC_DMA2_CLK_ENABLE()` | Bật xung nhịp cho DMA1 / DMA2 trong `RCC_AHB1ENR` |
| **Clock Timer APB1** | `__HAL_RCC_TIM2_CLK_ENABLE()` ... `__HAL_RCC_TIM7_CLK_ENABLE()` | Bật xung nhịp cho Timer trên bus APB1 (`RCC_APB1ENR`) |
| **Clock Timer APB2** | `__HAL_RCC_TIM1_CLK_ENABLE()`, `__HAL_RCC_TIM8_CLK_ENABLE()` | Bật xung nhịp cho Timer trên bus APB2 (`RCC_APB2ENR`) |
| **Clock USART / I2C / ADC** | `__HAL_RCC_USART1_CLK_ENABLE()`, `__HAL_RCC_I2C1_CLK_ENABLE()`, `__HAL_RCC_ADC1_CLK_ENABLE()` | Bật xung nhịp ngoại vi tương ứng trên APB1 hoặc APB2 |
| **Clock SYSCFG (APB2)** | `__HAL_RCC_SYSCFG_CLK_ENABLE()` | Bật xung nhịp khối SYSCFG để định tuyến ngắt ngoài EXTI |
| **Reset ngoại vi** | `__HAL_RCC_USART1_FORCE_RESET()`, `__HAL_RCC_USART1_RELEASE_RESET()` | Đưa thanh ghi ngoại vi về trạng thái mặc định rồi nhả Reset |
| **Cờ trạng thái & Reset** | `__HAL_RCC_GET_FLAG()`, `__HAL_RCC_CLEAR_RESET_FLAGS()` | Đọc cờ `RDY` / nguyên nhân Reset trong `RCC_CSR` và xóa cờ |

*Ví dụ áp dụng thực tế:*

```c
__HAL_RCC_GPIOA_CLK_ENABLE();
__HAL_RCC_USART1_CLK_ENABLE();
```

Mỗi macro `*_CLK_ENABLE()` của HAL thực chất thực hiện hai thao tác liên tiếp: ghi mức `1` vào bit tương ứng trong thanh ghi `RCC->*ENR`, sau đó đọc ngược lại thanh ghi đó để tránh trễ đường ống bus nội bộ.

### 2.7.7 Khảo sát và kiểm chứng Clock Tree trên Debugger

Trong học phần Lý thuyết Vi điều khiển, việc kiểm chứng hoạt động của khối RCC trên **Debugger** (Keil MDK hoặc STM32CubeIDE kết nối mạch nạp ST-Link) giúp sinh viên quan sát trực tiếp mối quan hệ giữa câu lệnh C và trạng thái bit thanh ghi phần cứng.

**Kịch bản khảo sát chuẩn (4 bước thực hiện trên Debugger):**

1. **Bước 1 – Đặt Breakpoint tại hai mốc:**
   - **Mốc A:** Ngay trước lệnh gọi `SystemClock_Config()` (hoặc `SystemClock_Config_BareMetal()`) trong `main()`.
   - **Mốc B:** Ngay sau lệnh gọi hàm cấu hình clock.
2. **Bước 2 – Quan sát trạng thái sau Reset (tại Mốc A):**
   - Mở cửa sổ **System Viewer / SFRs → `RCC`**, **`FLASH`**, **`PWR`** và cửa sổ **Watch** (thêm biến `SystemCoreClock`).
   - Ghi nhận: `RCC->CR` có `HSION = 1`, `HSIRDY = 1`, `HSEON = 0`, `PLLON = 0`; `RCC->CFGR` có `SWS = 00` (đang chạy bằng HSI 16 MHz); `FLASH->ACR` có `LATENCY = 0`; `SystemCoreClock = 16000000`.
3. **Bước 3 – Chạy từng bước (`Step Over`) qua từng bước cấu hình:**
   - Quan sát bit `HSERDY` chuyển từ `0 → 1` sau khi bật `HSEON`.
   - Quan sát `FLASH->ACR` cập nhật `LATENCY = 5` cùng `ICEN = DCEN = PRFTEN = 1`.
   - Quan sát thanh ghi `RCC->PLLCFGR` hiển thị chính xác giá trị `0x07402A04` và cờ `PLLRDY` lên `1`.
   - Quan sát `RCC->CFGR` cập nhật `HPRE = 0`, `PPRE1 = 5` (chia 4), `PPRE2 = 4` (chia 2) và `SWS` chuyển sang `10` (`PLLCLK`).
4. **Bước 4 – Xác nhận trạng thái ổn định (tại Mốc B):**
   - Kiểm tra biến `SystemCoreClock` đạt đúng **`168000000`**.
   - *(Mở rộng kiểm chứng phần cứng):* Nếu cấu hình thêm `HAL_RCC_MCOConfig(RCC_MCO1, RCC_MCO1SOURCE_PLLCLK, RCC_MCODIV_4)` để xuất `PLLCLK / 4` ra chân `PA8`, dùng máy hiện sóng đo tại `PA8` sẽ thu được sóng xung nhịp tần số 42 MHz.

### 2.7.8 Các lỗi thường gặp khi cấu hình Clock Tree

| STT | Lỗi thường gặp | Biểu hiện / Hậu quả | Nguyên nhân kỹ thuật | Hướng kiểm tra & Khắc phục |
| :---: | :--- | :--- | :--- | :--- |
| **1** | **Quên bật clock ngoại vi** | Ghi cấu hình thanh ghi ngoại vi nhưng không có tác dụng, ngoại vi không hoạt động | Chưa thiết lập bit Enable tương ứng trong `RCC_AHB1ENR` / `APB1ENR` / `APB2ENR` | Kiểm tra thanh ghi `*ENR` trên Debugger; luôn bật clock ngoại vi trước khi cấu hình |
| **2** | **Flash Latency không phù hợp** | Chương trình treo hoặc phát sinh lỗi ngoại lệ ngay khi chuyển `SYSCLK` lên 168 MHz | Số Wait States thiết lập thấp hơn yêu cầu ứng với tần số và dải điện áp cấp | Đối chiếu bảng Flash Wait States trong RM0090; cấu hình `LATENCY = 5WS` trước khi tăng clock |
| **3** | **Khai báo sai `HSE_VALUE`** | Thời gian `HAL_Delay()` sai tỷ lệ, tốc độ baud UART bị lệch sinh ký tự rác | Macro `HSE_VALUE` trong dự án (mặc định thường là 25 MHz) không khớp thạch anh thật trên kit (8 MHz) | Kiểm tra thạch anh thực tế trên bo mạch và khai báo lại `HSE_VALUE = 8000000U` trong cấu hình dự án |
| **4** | **HSE không khởi động** | Hàm cấu hình trả về `HAL_TIMEOUT` hoặc mã lỗi chờ `HSERDY` | Sai chế độ `HSE` / `HSEBYP`, hỏng thạch anh, sai tụ tải hoặc lỗi hàn mạch dao động | Kiểm tra cờ `HSERDY` trên Debugger và đo kiểm mạch dao động phần cứng |
| **5** | **Main PLL không khóa pha** | Cờ `PLLRDY` không lên `1`, hệ thống không chuyển được sang PLL | Tham số `PLLM`, `PLLN`, `PLLP`, `PLLQ` vi phạm dải `f_VCO_IN` hoặc `f_VCO_OUT`, hoặc thay đổi `PLLCFGR` khi PLL đang bật | Kiểm tra điều kiện ràng buộc trong RM0090; luôn tắt PLL trước khi ghi `RCC_PLLCFGR` |
| **6** | **Vượt tần số giới hạn bus APB** | Ngoại vi trên APB1/APB2 hoạt động không ổn định | Chọn `PPRE1` hoặc `PPRE2` quá nhỏ khiến `PCLK1 > 42 MHz` hoặc `PCLK2 > 84 MHz` | Thiết lập `PPRE1 ≥ /4` và `PPRE2 ≥ /2` khi `HCLK = 168 MHz` |
| **7** | **Sai lệch miền clock `PLL48CK`** | USB OTG FS không nhận diện được thiết bị trên máy tính hoặc SDIO/RNG hoạt động sai | Tính sai hệ số `PLLQ` hoặc khai báo sai tần số đầu vào HSE khiến `f_PLL48CK ≠ 48 MHz` | Kiểm tra phương trình `f_VCO_OUT / Q = 48 MHz` (với 336 MHz, chọn `Q = 7`) và dung sai clock theo yêu cầu chuẩn USB |
| **8** | **Nhầm `PCLK` với `TIMxCLK`** | Chu kỳ ngắt Timer hoặc tần số PWM sai lệch gấp 2 lần so với tính toán | Lấy trực tiếp `PCLK1` (42 MHz) hoặc `PCLK2` (84 MHz) thay vì áp dụng quy tắc nhân đôi khi `APB Prescaler > 1` | Luôn xác định `TIM_APB1 = 84 MHz` và `TIM_APB2 = 168 MHz` với cấu hình chuẩn |

---

## 2.8 Tóm tắt chương

1. **Khối RCC và Clock Gating:** RCC quản lý việc chọn nguồn, nhân/chia và phân phối xung nhịp. Clock Gating ngăn xung nhịp đi vào các ngoại vi không sử dụng nhằm giảm công suất tiêu thụ động (`P_dynamic = α · C · V_DD² · f`). Quy tắc an toàn là luôn bật clock ngoại vi trước khi cấu hình.
2. **Bốn nguồn xung nhịp gốc:** HSI (16 MHz, RC nội), HSE (thạch anh/xung ngoài, ví dụ 8 MHz trên kit), LSI (~32 kHz, RC nội cho IWDG) và LSE (32.768 kHz, thạch anh ngoài cho RTC).
3. **Main PLL:** Gồm 5 khối theo RM0090 (`PLLSRC`, `M`, `VCO/N`, `P`, `Q`). Với `HSE = 8 MHz`, bộ tham số `M = 4, N = 168, P = 2, Q = 7` tạo `f_VCO_IN = 2 MHz`, `f_VCO_OUT = 336 MHz`, `PLLCLK = 168 MHz` và `PLL48CK = 48 MHz` (`RCC_PLLCFGR = 0x07402A04`).
4. **Hệ thống CSS:** Giám sát HSE; khi xảy ra sự cố, tự động vô hiệu hóa HSE, chuyển `SYSCLK` về HSI (nếu HSE đang cấp clock hệ thống), dựng cờ `CSSF`, gửi ngắt `NMI` và có thể kích hoạt ngõ Break của `TIM1`/`TIM8`.
5. **Cây xung nhịp chuẩn:** `SYSCLK = 168 MHz`, `HCLK = 168 MHz`, `PCLK1 = 42 MHz`, `PCLK2 = 84 MHz`. Do bộ chia APB đều lớn hơn 1, xung nhịp cấp cho Timer đạt **84 MHz** (APB1) và **168 MHz** (APB2).
6. **Quá trình Boot:** Gồm giai đoạn phần cứng (lấy mẫu `BOOT0`/`BOOT1` cho 3 chế độ Flash/System Memory/SRAM, ánh xạ `0x00000000`, nạp `MSP` và `PC`) và giai đoạn phần mềm (`Reset_Handler`, `SystemInit()`, khởi tạo môi trường C rồi vào `main()`).
7. **Trình tự cấu hình 168 MHz:** Phải tuân thủ đúng thứ tự bật `PWR` và chọn Voltage Scale 1 → bật `HSE` → thiết lập `Flash Latency = 5WS` → thiết lập bộ chia bus → cấu hình và bật `PLL` → chuyển `SW` và chờ `SWS` → gọi `SystemCoreClockUpdate()`.

> [!NOTE] **Liên thông với Học phần Thực hành:**
> Chương này tập trung làm chủ kiến trúc, thanh ghi và khảo sát kiểm chứng trên Debugger. Hoạt động xuất xung ra chân `MCO1` (`PA8`) và đo dạng sóng thực tế bằng Oscilloscope sẽ được kiểm chứng trực tiếp trong học phần Thực hành Vi điều khiển.

---

## 2.9 Câu hỏi ôn tập

1. Trình bày vai trò của khối RCC trên STM32F407. Giải thích nguyên lý Clock Gating dựa trên biểu thức công suất tiêu thụ động của mạch CMOS và làm rõ vì sao không nên nói Clock Gating triệt tiêu hoàn toàn dòng điện rò tĩnh.
2. So sánh bốn nguồn dao động HSI, HSE, LSI và LSE về cấu tạo, đặc tính ổn định và mục đích sử dụng. Vì sao tần số thạch anh LSE thường là 32.768 kHz?
3. Phân rã sơ đồ khối Main PLL theo RM0090 thành 5 khối chức năng và giải thích vai trò của từng hệ số `M, N, P, Q`.
4. Với nguồn `HSE = 8 MHz`, hãy giải thích cách lựa chọn bộ tham số `M, N, P, Q` để tạo đồng thời `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz`, đồng thời kiểm chứng các điều kiện ràng buộc của VCO.
5. Phân tích mối quan hệ giữa `SYSCLK`, `HCLK`, `PCLK1`, `PCLK2` và xung nhịp cấp cho Timer (`TIMxCLK`). Vì sao trong cấu hình 168 MHz, bus APB1 chạy ở 42 MHz nhưng TIM6 lại nhận xung nhịp 84 MHz?
6. Trình bày nguyên lý làm việc của hệ thống CSS khi xảy ra sự cố mất dao động HSE. Nêu các nguyên tắc cần tuân thủ khi viết mã xử lý bên trong `NMI_Handler()` và `HAL_RCC_CSSCallback()`.
7. Phân biệt giai đoạn phần cứng và giai đoạn phần mềm trong tiến trình khởi động (Boot Sequence) của STM32F407. Trình bày 3 chế độ khởi động theo trạng thái chân `BOOT0` và `BOOT1` (`PB2`).
8. Giải thích vai trò của `Flash Latency` khi tăng tần số CPU lên 168 MHz; phân biệt tác dụng của trường `LATENCY` với các bit `PRFTEN`, `ICEN`, `DCEN` trong thanh ghi `FLASH_ACR`.

---

## 2.10 Bài tập áp dụng, tính toán và khảo sát Debugger

### Bài 1. Tính toán tham số Main PLL và giá trị thanh ghi `RCC_PLLCFGR`

Một bo mạch thiết kế sử dụng thạch anh ngoài `HSE = 12 MHz`. Hãy xác định các hệ số `M, N, P, Q` để tạo `SYSCLK = 168 MHz` và `PLL48CK = 48 MHz` với điều kiện `f_VCO_IN = 2 MHz`, sau đó tính giá trị thập lục phân cần ghi vào thanh ghi `RCC_PLLCFGR`.

**Lời giải hướng dẫn:**
- Chọn `M = 12 MHz / 2 MHz = 6` (thỏa mãn `2 ≤ M ≤ 63`).
- Chọn `N = 168` → `f_VCO_OUT = 2 MHz × 168 = 336 MHz` (thỏa mãn 192 – 432 MHz).
- Chọn `P = 2` (mã bit `00`) → `SYSCLK = 336 MHz / 2 = 168 MHz`.
- Chọn `Q = 7` → `PLL48CK = 336 MHz / 7 = 48 MHz`.

Ghép các trường bit vào thanh ghi `RCC_PLLCFGR` (`PLLM = 6` tại `[5:0]`, `PLLN = 168` tại `[14:6]`, `PLLP = 00` tại `[17:16]`, `PLLSRC = 1` tại `[22]`, `PLLQ = 7` tại `[27:24]`):

```text
RCC_PLLCFGR = (6 << 0) | (168 << 6) | (0 << 16) | (1 << 22) | (7 << 24)
            = 0x00000006 | 0x00002A00 | 0x00000000 | 0x00400000 | 0x07000000
            = 0x07402A06
```

*(So sánh: Với `HSE = 8 MHz` và `M = 4`, giá trị tương ứng là `0x07402A04`.)*

### Bài 2. Tính toán cơ sở thời gian Timer trên APB1

Dựa trên Clock Tree chuẩn của chương (`TIM6CLK = 84 MHz`), hãy tính giá trị thanh ghi `TIM6->PSC` và `TIM6->ARR` để tạo sự kiện tràn chu kỳ `T = 0,5 s` với tần số đếm mong muốn `f_CNT = 10 kHz`.

**Lời giải hướng dẫn:**

Tính hệ số chia trước `PSC` từ tần số đếm mong muốn:

$$
f_{\text{CNT}} = \frac{TIM6CLK}{\text{PSC} + 1} \implies \text{PSC} = \frac{84\,000\,000}{10\,000} - 1 = 8399
$$

Tính giá trị nạp lại `ARR` từ chu kỳ tràn `T = 0,5 s`:

$$
T = \frac{(\text{PSC} + 1)(\text{ARR} + 1)}{TIM6CLK} \implies \text{ARR} = f_{\text{CNT}} \times T - 1 = 10\,000 \times 0{,}5 - 1 = 4999
$$

Kết quả: `TIM6->PSC = 8399`, `TIM6->ARR = 4999`.

### Bài 3. Tính toán chu kỳ PWM của TIM1 trên APB2

Bộ định thời `TIM1` (thuộc APB2) nhận xung nhịp `TIM1CLK = 168 MHz`. Đặt `TIM1->PSC = 0`, hãy tính giá trị `TIM1->ARR` để tạo tần số sóng mang PWM `f_PWM = 20 kHz`.

**Lời giải hướng dẫn:**

$$
f_{\text{PWM}} = \frac{TIM1CLK}{(\text{PSC} + 1)(\text{ARR} + 1)} \implies \text{ARR} = \frac{168\,000\,000}{20\,000} - 1 = 8399
$$

Kết quả: `TIM1->ARR = 8399`.

### Bài 4. Bài tập khảo sát thực hành trên Debugger

Thực hiện trên dự án STM32F407VET6 (Keil MDK hoặc STM32CubeIDE) ở chế độ Debug với hàm `SystemClock_Config_BareMetal()` (mục 2.7.2):
1. Đặt Breakpoint ngay đầu hàm `main()` (trước khi cấu hình clock) và ngay sau khi hàm cấu hình clock kết thúc. Lập bảng so sánh giá trị đọc được từ cửa sổ Peripheral/SFR của các thanh ghi: `RCC->CR`, `RCC->PLLCFGR`, `RCC->CFGR`, `FLASH->ACR`, `PWR->CR` và biến `SystemCoreClock` tại hai thời điểm.
2. Thử cấu hình thêm chế độ không bật `RCC_AHB1ENR_GPIOAEN` trước lệnh ghi `GPIOA->MODER`, đặt Breakpoint sau lệnh ghi và quan sát giá trị thực tế trong thanh ghi `GPIOA->MODER` trên Debugger; sau đó bật lại `GPIOAEN` và so sánh kết quả.
3. Gọi các hàm `HAL_RCC_GetSysClockFreq()`, `HAL_RCC_GetHCLKFreq()`, `HAL_RCC_GetPCLK1Freq()`, `HAL_RCC_GetPCLK2Freq()` lưu vào 4 biến toàn cục và kiểm chứng giá trị trong cửa sổ Live Watch.

---

## 2.11 Tài liệu tham khảo

1. STMicroelectronics, *RM0090 Reference Manual (Rev 21) – STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm®-based 32-bit MCUs*, Chapter 3 (Embedded Flash memory interface) & Chapter 7 (Reset and clock control for STM32F405xx/07xx – RCC).
2. STMicroelectronics, *STM32F407xx Datasheet – Arm Cortex-M4 32-bit MCU+FPU*.
3. STMicroelectronics, *AN2867 – Oscillator Design Guide for STM8AF/AL/S and STM32 Microcontrollers*.
4. STMicroelectronics, *AN4013 – STM32 Cross-Series Timer Overview*.
5. STMicroelectronics, *PM0214 – STM32 Cortex-M4 MCUs and MPUs Programming Manual*.
6. STMicroelectronics, *UM1725 – Description of STM32F4 HAL and Low-Layer Drivers*.

---

> [!NAV] **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 01: Kiến trúc lõi ARM Cortex-M4 và Bus Matrix](Chương%2001%20-%20Kiến%20trúc%20lõi%20ARM%20Cortex-M4%20và%20Bus%20Matrix.md) | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]] | [Chương 03: Cơ sở ngôn ngữ C trong lập trình Bare-Metal →](Chương%2003%20-%20Cơ%20sở%20ngôn%20ngữ%20C%20trong%20lập%20trình%20Bare-Metal.md)

---

**Thẻ liên kết chủ đề**: #stm32f4 #arm_cortex_m4 #giao_trinh #chuong_02 #clock_tree #rcc #hse #pll #168mhz #clock_gating #css #boot_sequence #reset_handler #system_init #flash_latency #rm0090 #bare_metal #hal #debugger
