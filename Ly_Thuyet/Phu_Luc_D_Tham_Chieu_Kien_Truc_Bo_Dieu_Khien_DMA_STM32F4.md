> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 10: ADC & DAC (tích hợp DMA)](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 11: UART/USART (tích hợp DMA) →](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)

---

# Phụ lục D: Tham chiếu Kiến trúc Bộ điều khiển DMA trên STM32F4


> [!NOTE]
> **Tóm tắt nội dung chương:**
> - Vấn đề quá tải CPU khi tự chép dữ liệu từ ngoại vi và so sánh ba phương thức truyền nhận: Polling, Ngắt (Interrupt) và DMA.
> - Kiến trúc phần cứng DMA của STM32F407: hai bộ điều khiển độc lập DMA1 và DMA2; mỗi bộ gồm 8 Stream, mỗi Stream ghép kênh tới 8 Channel yêu cầu; các vùng nhớ DMA truy cập được và giới hạn của vùng nhớ CCM RAM.
> - Cơ chế hoạt động của bộ đệm FIFO, chế độ Direct mode, quy tắc căn chỉnh độ rộng dữ liệu (Byte, Half-Word, Word), mức ưu tiên phân xử (Arbiter) và bảng ánh xạ yêu cầu ngoại vi chuẩn RM0090.
> - Hai chế độ vận hành cốt lõi: Normal mode và Circular mode; hệ thống cờ trạng thái HTIF, TCIF, TEIF và cơ chế ngắt đệm đôi Ping-Pong.
> - Lập trình Bare-metal CMSIS qua các thanh ghi cốt lõi (`DMA_SxCR`, `NDTR`, `PAR`, `M0AR`, `FCR`) và lập trình chuẩn HAL (`DMA_HandleTypeDef`, `HAL_DMA_Start_IT`, macro `__HAL_LINKDMA`).
> - Hai bài toán ứng dụng thực chiến trên kit STM32F407VET6 (F4VE) không cần linh kiện ngoài: sao chép dữ liệu Memory-to-Memory so sánh hiệu năng chu kỳ lệnh với hàm `memcpy()`, và Timer kích hoạt DMA điều khiển LED D1 (PA6) / LED D3 (PA7) nhấp nháy luân phiên tự động khi CPU hoàn toàn nghỉ trong lệnh `__WFI()`.
> - Bảng tra cứu cấu hình DMA chuẩn hóa cho các ngoại vi sẽ học trong các chương tiếp theo (ADC, DAC, USART, SPI, I2C, Timer).

> [!IMPORTANT] **Vị trí của DMA trong cấu trúc học liệu:**
> DMA **không** tổ chức thành một chương học độc lập tách rời ngoại vi. Kiến thức DMA được tích hợp trực tiếp vào các chương ghép nối phù hợp — tiêu biểu là **[Chương 10: ADC & DAC](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md)** (thu thập chuỗi mẫu ADC liên tục) và **[Chương 11: UART/USART](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)** (truyền nhận không chặn kết hợp ngắt IDLE) — theo đúng trình tự 6 bước: *Nguyên lý → Thanh ghi → Polling → Ngắt → DMA → So sánh*. Phụ lục D này lưu giữ tài liệu tra cứu chuyên sâu về kiến trúc DMA1/DMA2, bảng ánh xạ Stream/Channel, chế độ FIFO, bẫy CCM RAM và truyền Bộ nhớ–Bộ nhớ (M2M) để sinh viên tra cứu khi cần.

> [!NOTE] **Mục tiêu học tập**
> Sau khi học xong chương này, người học có thể:
> 1. Giải thích được bản chất nguyên lý vì sao DMA giải phóng tải tính toán cho CPU và phân biệt ba kiểu truyền dữ liệu (P→M, M→P, M→M).
> 2. Phân biệt sự khác nhau giữa DMA1 và DMA2; tra cứu chính xác Stream và Channel của một ngoại vi cụ thể theo bảng ánh xạ phần cứng của RM0090.
> 3. Cấu hình đúng độ rộng dữ liệu (PSIZE/MSIZE), kiểu tăng địa chỉ con trỏ (PINC/MINC), và lựa chọn đúng chế độ Normal hoặc Circular cho từng bài toán nhúng.
> 4. Làm chủ phương pháp lập trình DMA bằng cả hai cấp độ: thanh ghi CMSIS Bare-metal và thư viện HAL chuẩn; viết thành thạo các hàm Callback xử lý ngắt truyền xong và ngắt nửa khối.
> 5. Nhận diện và khắc phục triệt để các lỗi kinh điển: đặt bộ đệm trong vùng nhớ CCM RAM, chọn sai Stream/Channel, xung đột độ rộng dữ liệu, hoặc sử dụng con trỏ bộ đệm là biến cục bộ trên Stack.

> [!NOTE] **Kiến thức cần có**
> - Chương 1: Kiến trúc bus đa tầng Multi-AHB Bus Matrix và bản đồ bộ nhớ (Memory Map) của STM32F407.
> - Chương 6: Bộ quản lý ngắt NVIC và quy trình xử lý ngắt ngoại vi.
> - Chương 7: Bộ định thời Timer, cơ chế sự kiện cập nhật (Update Event - UEV) và bit cho phép DMA `UDE` trong thanh ghi `TIMx_DIER`.

---

## D.1 Tổng quan về DMA

### D.1.1 Vấn đề của việc CPU tự chép dữ liệu

Trong các ứng dụng nhúng thời gian thực, vi điều khiển thường xuyên phải giao tiếp và trao đổi dữ liệu với các khối ngoại vi tốc độ cao như cổng nối tiếp USART, bộ chuyển đổi tương tự - số ADC, bộ thu phát SPI hoặc thẻ nhớ SD. 

Giả sử giao tiếp USART đang nhận luồng dữ liệu liên tục ở tốc độ $115200\text{ bps}$ (khung truyền chuẩn 8N1: 1 Start bit, 8 Data bit, 1 Stop bit, tức 10 bit cho mỗi byte dữ liệu). Trong mỗi giây, đường truyền sẽ đưa vào thanh ghi nhận dữ liệu:

$$\text{Số byte/giây} = \frac{115200}{10} = 11520\text{ byte/s}$$

Nếu hệ thống sử dụng cơ chế ngắt thu nhận từng byte (`RXNE - Receive Data Register Not Empty`), CPU sẽ phải chịu áp lực cực lớn:
- Cứ mỗi $86.8\ \mu\text{s}$, một yêu cầu ngắt lại phát sinh.
- CPU buộc phải tạm dừng chương trình chính, cất ngữ cảnh (Context Saving: đẩy 8 thanh ghi R0–R3, R12, LR, PC, xPSR lên Stack), nhảy vào bảng véc-tơ ngắt, thực thi hàm phục vụ ngắt `USARTx_IRQHandler()`, đọc byte dữ liệu từ `USART_DR` ghi vào một mảng trong SRAM, rồi khôi phục ngữ cảnh (Context Restoring) để quay về chương trình chính.
- Với $11520$ lần ngắt mỗi giây, vi điều khiển tiêu tốn một lượng chu kỳ xung nhịp khổng lồ chỉ để làm một công việc đơn giản là **chép từng byte dữ liệu từ thanh ghi ngoại vi vào bộ nhớ RAM**.

Nếu nâng tốc độ giao tiếp lên mức cao hơn như $921600\text{ bps}$, số lượng ngắt sẽ tăng vọt lên tới $92160$ lần mỗi giây (cứ mỗi $10.85\ \mu\text{s}$ có một ngắt). Khi đó, CPU gần như bị nghẽn hoàn toàn trong vòng xoáy ngắt, không còn thời gian tính toán cho các thuật toán điều khiển PID, xử lý số tín hiệu DSP hay giao tiếp giao diện người dùng.

Rõ ràng, hành động chép dữ liệu từ một thanh ghi ngoại vi vào RAM (hoặc ngược lại) là một chuỗi thao tác lặp đi lặp lại hoàn toàn cơ học, không đòi hỏi bất kỳ năng lực tính toán hay xử lý logic nào của lõi số học ALU. Để giải quyết triệt để vấn đề này, kiến trúc ARM Cortex-M tích hợp khối phần cứng chuyên dụng có tên là **DMA (Direct Memory Access - Truy cập bộ nhớ trực tiếp)**.

---

### D.1.2 DMA là gì

**DMA (Direct Memory Access)** là một khối ngoại vi phần cứng thông minh được trang bị cổng chủ bus (Bus Master) độc lập. Khối DMA có khả năng tự chủ động tạo địa chỉ, phát tín hiệu điều khiển đọc và ghi dữ liệu trực tiếp qua hệ thống bus ma trận (Bus Matrix) mà **hoàn toàn không cần sự can thiệp của lõi CPU**.

Sau khi CPU thiết lập xong các thông số khởi tạo ban đầu (địa chỉ nguồn, địa chỉ đích, số lượng phần tử dữ liệu cần truyền), CPU có thể hoàn toàn rảnh tay để thực hiện các tác vụ tính toán phức tạp khác hoặc đi vào chế độ tiết kiệm năng lượng (`Sleep` / `__WFI()`). Khối DMA sẽ túc trực lắng nghe yêu cầu phần cứng từ ngoại vi. Mỗi khi ngoại vi sẵn sàng, DMA sẽ tự động chuyển giao dữ liệu. Khi toàn bộ khối dữ liệu đã được truyền xong (hoặc truyền xong một nửa), bộ điều khiển DMA mới phát ra một tín hiệu ngắt duy nhất để báo cho CPU biết nhằm xử lý kết quả.

DMA trên vi điều khiển STM32F4 hỗ trợ ba chế độ truyền dữ liệu cơ bản:
1. **Ngoại vi sang Bộ nhớ (Peripheral-to-Memory, ký hiệu P→M):** Đọc dữ liệu từ thanh ghi dữ liệu của ngoại vi và ghi tuần tự vào một mảng đệm trong bộ nhớ SRAM (Ví dụ: ADC chuyển đổi kết quả đa kênh, USART nhận chuỗi ký tự, SPI nhận khung truyền).
2. **Bộ nhớ sang Ngoại vi (Memory-to-Peripheral, ký hiệu M→P):** Đọc dữ liệu từ mảng trong bộ nhớ Flash hoặc SRAM và ghi tuần tự vào thanh ghi dữ liệu của ngoại vi (Ví dụ: phát chuỗi ký tự qua USART, xuất bảng mẫu sóng sin ra DAC, xuất chuỗi dữ liệu ra thanh ghi điều khiển chân GPIO).
3. **Bộ nhớ sang Bộ nhớ (Memory-to-Memory, ký hiệu M→M):** Đọc dữ liệu từ một vùng nhớ (Flash hoặc SRAM) và chép nhanh sang một vùng nhớ khác trong SRAM tương tự như hàm `memcpy()`. Trong STM32F407, **chỉ có bộ điều khiển DMA2 mới có khả năng thực hiện truyền Memory-to-Memory**.

```
                BA CÁCH CHUYỂN DỮ LIỆU TỪ NGOẠI VI VÀO BỘ NHỚ
  ─────────────────────────────────────────────────────────────────────────────
  1. POLLING (Chặn - Blocking):
     [ Ngoại vi ] ──(Cờ báo sẵn sàng)──> [ CPU kiểm tra liên tục ] (Treo vòng lặp)
                                                  │
                                                  ▼ (CPU tự đọc & ghi)
                                           [ Bộ nhớ SRAM ]
  ─────────────────────────────────────────────────────────────────────────────
  2. NGẮT (Interrupt - Non-blocking từng byte):
     [ Ngoại vi ] ──(Ngắt IRQ mỗi byte)─> [ CPU dừng tác vụ chính ]
                                                  │
                                                  ▼ (ISR chép từng phần tử)
                                           [ Bộ nhớ SRAM ]
  ─────────────────────────────────────────────────────────────────────────────
  3. DMA (Truy cập bộ nhớ trực tiếp):
     [ Ngoại vi ] ──(DMA Request)───────> [ Bộ điều khiển DMA ]
                                                  │
                                                  ├──(Tự đọc/ghi qua Bus Matrix)──> [ SRAM ]
                                                  ▼
     [ CPU rảnh hoàn toàn ] <──(1 ngắt báo khi xong khối)──┘
```
*Hình D.1 – Ba cách chuyển dữ liệu từ ngoại vi vào bộ nhớ (Polling, Ngắt và DMA).*

---

#### Bảng D.1 – So sánh ba phương thức chuyển dữ liệu trong hệ thống nhúng

| Tiêu chí so sánh | Phương thức Polling (Hỏi vòng) | Phương thức Ngắt (Interrupt) | Phương thức DMA (Direct Memory Access) |
|---|---|---|---|
| **Bộ phận thực hiện chép dữ liệu** | Lõi CPU | Lõi CPU (thực thi trong hàm ISR) | Phần cứng bộ điều khiển DMA |
| **Kiểu chờ đợi của CPU** | Chặn hoàn toàn (Blocking: CPU bị giam trong vòng lặp `while`) | Không chặn (Non-blocking: CPU làm việc khác, ngắt báo khi có dữ liệu) | Không chặn hoàn toàn, CPU chỉ nhận ngắt khi hoàn tất cả khối |
| **Mức độ tiêu tốn tải CPU** | Rất cao (100% thời gian khi chờ truyền nhận) | Trung bình, tăng tuyến tính theo tốc độ truyền dữ liệu | Thấp nhất (gần như 0% trong suốt quá trình truyền) |
| **Tần suất phát sinh ngắt** | Không sử dụng ngắt | 1 lần ngắt cho **mỗi phần tử dữ liệu** (byte/half-word) | 1 lần ngắt cho **toàn bộ khối dữ liệu** (hoặc nửa khối) |
| **Độ phức tạp cấu hình** | Rất đơn giản, ít dòng lệnh | Trung bình (cần cấu hình NVIC và viết ISR) | Phức tạp hơn (cần cấu hình Stream, Channel, FIFO, Arbiter) |
| **Trường hợp áp dụng tối ưu** | Dữ liệu rất ít, thỉnh thoảng mới gửi, không đòi hỏi tốc độ | Dữ liệu ngắt quãng, lưu lượng từ nhỏ đến trung bình | Dữ liệu liên tục, khối lượng lớn, tần số lấy mẫu cao |

---

### D.1.3 Khi nào nên dùng DMA

DMA mang lại ưu thế vượt trội về hiệu năng hệ thống, nhưng việc thiết lập một luồng truyền DMA cũng đòi hỏi một số lượng chu kỳ xung nhịp nhất định để CPU ghi cấu hình vào các thanh ghi phần cứng. Do đó, kỹ sư nhúng cần cân nhắc:

- **Các ứng dụng BẮT BUỘC hoặc RẤT NÊN sử dụng DMA:**
  - Thu thập tín hiệu tương tự đa kênh từ bộ chuyển đổi ADC (quét liên tục các cảm biến và lưu trực tiếp vào mảng mà không gián đoạn chương trình).
  - Xuất tín hiệu dạng sóng liên tục ra bộ chuyển đổi DAC (kết hợp với bộ định thời Timer để tạo sóng sin, sóng tam giác mượt mà).
  - Truyền nhận các gói dữ liệu lớn qua giao tiếp USART, SPI, I2C (giao tiếp module Wi-Fi/Bluetooth, nạp dữ liệu hiển thị màn hình màu TFT LCD, đọc ghi bộ nhớ Flash SPI).
  - Đọc ghi khối dữ liệu tốc độ cao với thẻ nhớ SD qua giao diện SDIO.
  - Sao chép nhanh các khối dữ liệu lớn giữa các phân vùng bộ nhớ RAM (M2M).
- **Các trường hợp KHÔNG CẦN THIẾT dùng DMA:**
  - Truyền nhận các gói dữ liệu quá ngắn (ví dụ gửi 1 hoặc 2 ký tự điều khiển qua UART). Khi đó, chi phí xung nhịp để CPU khởi tạo và bật luồng DMA còn tốn kém hơn việc ghi trực tiếp vào thanh ghi dữ liệu bằng lệnh thông thường.
  - Tần suất giao tiếp rất thưa thớt (vài giây một lần nhấn nút).
  - Các hệ thống quá khan hiếm tài nguyên Stream DMA mà ngoại vi đó không đòi hỏi tốc độ cao.

---

## D.2 Kiến trúc DMA của STM32F407

### D.2.1 Hai bộ DMA và tám Stream độc lập

Vi điều khiển STM32F407 được trang bị **hai bộ điều khiển DMA độc lập: DMA1 và DMA2**. Mỗi bộ điều khiển được kết nối với hệ thống Bus Matrix đa tầng và sở hữu **8 Stream (luồng truyền dữ liệu từ Stream 0 đến Stream 7)**.

Mỗi Stream hoạt động như một kênh truyền dẫn phần cứng độc lập hoàn toàn, sở hữu bộ đếm phần tử riêng, các thanh ghi địa chỉ nguồn/đích riêng, và bộ đệm FIFO riêng. 

Mỗi Stream được tích hợp một bộ ghép kênh (Multiplexer) cho phép lựa chọn tín hiệu kích hoạt từ **tối đa 8 Channel (kênh phần cứng từ Channel 0 đến Channel 7)**. Tuy nhiên, tại một thời điểm vận hành, mỗi Stream chỉ có thể được kết nối và phục vụ duy nhất cho 1 Channel, được xác định thông qua trường bit `CHSEL[2:0]` trong thanh ghi điều khiển `DMA_SxCR`.

```
                    KIẾN TRÚC BUS MATRIX VÀ PHÂN BỐ HAI BỘ DMA
  ┌────────────────────────────────────────────────────────────────────────┐
  │                           LÕI CORTEX-M4                                │
  │    [I-Bus]                [D-Bus]                   [S-Bus]            │
  └───────┬──────────────────────┬─────────────────────────┬───────────────┘
          │                      │                         │
          │                      ▼                         │
          │             ┌────────────────┐                 │
          │             │    CCM RAM     │ (64 KB)         │
          │             │  (0x10000000)  │ (Chỉ CPU đọc/ghi)
          │             └────────────────┘ (DMA KHÔNG VÀO ĐƯỢC)
          │                      │                         │
  ════════╪══════════════════════╪═════════════════════════╪════════════════ (AHB Bus Matrix)
          │                      │                         │
          ├──────────────────────┴─────────────────────────┼──────────────────┐
          ▼                                                ▼                  ▼
   ┌─────────────┐                                  ┌─────────────┐    ┌─────────────┐
   │ Flash Memo  │                                  │    SRAM1    │    │    SRAM2    │
   │ (1 MB Flash)│                                  │   (112 KB)  │    │   (16 KB)   │
   └──────┬──────┘                                  └──────┬──────┘    └──────┬──────┘
          │                                                │                  │
  ════════╪════════════════════════════════════════════════╪══════════════════╪══════════════
          │                                                │                  │
          ▼                                                ▼                  ▼
   ┌─────────────────────────────────────────────────────────────────────────────────┐
   │                       BỘ ĐIỀU KHIỂN DMA2 (Master trên AHB)                       │
   │   - 8 Stream độc lập (Stream 0 .. Stream 7)                                     │
   │   - Truy cập: Flash, SRAM1, SRAM2, Ngoại vi APB1/APB2 VÀ NGOẠI VI AHB (GPIO)   │
   │   - Hỗ trợ truyền Memory-to-Memory (M2M)                                        │
   └───────────────────────────────────────┬─────────────────────────────────────────┘
                                           │
  ═════════════════════════════════════════╪═════════════════════════════════════════════════
                                           │
                                           ▼
   ┌─────────────────────────────────────────────────────────────────────────────────┐
   │                       BỘ ĐIỀU KHIỂN DMA1 (Master trên AHB)                       │
   │   - 8 Stream độc lập (Stream 0 .. Stream 7)                                     │
   │   - Truy cập: Flash, SRAM1, SRAM2, Ngoại vi trên bus APB1                       │
   │   - KHÔNG TRUY CẬP ĐƯỢC ngoại vi trên AHB (GPIO A..I)                           │
   │   - KHÔNG HỖ TRỢ truyền Memory-to-Memory                                        │
   └─────────────────────────────────────────────────────────────────────────────────┘
```
*Hình D.2 – Hai bộ DMA và các vùng nhớ, ngoại vi mà chúng truy cập (Tham khảo RM0090).*

---

#### Bảng D.2 – So sánh đặc tính kỹ thuật giữa DMA1 và DMA2

| Tiêu chí kỹ thuật | Bộ điều khiển DMA1 | Bộ điều khiển DMA2 |
|---|---|---|
| **Số lượng Stream độc lập** | 8 Stream (`DMA1_Stream0` .. `DMA1_Stream7`) | 8 Stream (`DMA2_Stream0` .. `DMA2_Stream7`) |
| **Ngoại vi truy cập được** | Chỉ truy cập các ngoại vi trên bus **APB1** | Truy cập ngoại vi trên **APB1, APB2 và toàn bộ bus AHB** |
| **Truy cập thanh ghi GPIO** | **KHÔNG** (GPIO nằm trên bus AHB1) | **CÓ** (Truy cập trực tiếp thanh ghi `GPIOA` .. `GPIOI`) |
| **Truyền Memory-to-Memory (M2M)** | **KHÔNG HỖ TRỢ** | **CÓ HỖ TRỢ** (trên mọi Stream của DMA2) |
| **Ngoại vi tiêu biểu kết nối** | USART2, USART3, UART4, UART5, SPI2, SPI3, I2C1..3, DAC1..2, TIM2..TIM7 | ADC1..3, USART1, USART6, SPI1, TIM1, TIM8, SDIO |

> [!NOTE] **Lưu ý then chốt về cổng GPIO:**
> Do giới hạn kết nối của Bus Matrix, cổng ngoại vi của DMA1 không có đường dẫn tới bus AHB1. Vì vậy, nếu muốn sử dụng DMA để ghi hoặc đọc trạng thái các chân GPIO (ví dụ ghi vào thanh ghi `GPIOx_BSRR` hoặc đọc `GPIOx_IDR`), lập trình viên **bắt buộc phải sử dụng DMA2**.

---

### D.2.2 Vùng nhớ mà DMA truy cập được và Cạm bẫy CCM RAM

Để sử dụng DMA một cách an toàn và chính xác, người lập trình phải nắm vững bản đồ bộ nhớ (Memory Map) của chip STM32F407:

#### Bảng D.3 – Khả năng truy cập của bộ điều khiển DMA vào các vùng nhớ STM32F407

| Vùng bộ nhớ | Địa chỉ bắt đầu | Dung lượng | Khả năng truy cập của DMA | Ghi chú kỹ thuật |
|---|---|---|---|---|
| **SRAM1** | `0x2000 0000` | $112\text{ KB}$ | **Đọc và Ghi** | Vùng nhớ chính để cấp phát biến toàn cục, mảng đệm DMA |
| **SRAM2** | `0x2001 C000` | $16\text{ KB}$ | **Đọc và Ghi** | Vùng nhớ phụ kết nối qua Bus Matrix, dùng tốt cho DMA |
| **Flash nội** | `0x0800 0000` | $1\text{ MB}$ / $512\text{ KB}$ | **Chỉ Đọc (Read-only)** | Chỉ có thể làm vùng nguồn (Source), không thể làm đích ghi |
| **CCM RAM** | `0x1000 0000` | $64\text{ KB}$ | **HOÀN TOÀN KHÔNG TRUY CẬP ĐƯỢC** | Cực kỳ nguy hiểm: DMA truy cập vào đây sẽ báo lỗi ngay lập tức |
| **Thanh ghi ngoại vi** | `0x4000 0000` trở lên | — | **Đọc và Ghi** | Tùy thuộc vào DMA1 (chỉ APB1) hoặc DMA2 (AHB, APB1, APB2) |

> [!WARNING] **Cạm bẫy kinh điển: Đặt bộ đệm DMA trong vùng nhớ CCM RAM**
> Khối bộ nhớ **CCM RAM (Core Coupled Memory - 64 KB)** được kết nối trực tiếp và độc quyền với bus dữ liệu D-bus của lõi ARM Cortex-M4 nhằm đạt tốc độ truy xuất không có độ trễ (0 wait-state). CCM RAM **hoàn toàn không được kết nối với Bus Matrix đa tầng**.
> Do đó, các bộ điều khiển DMA hoàn toàn "mù" đối với vùng nhớ này. Nếu bạn khai báo một mảng đệm và đặt thuộc tính cho nó nằm trong CCM RAM:
> ```c
> uint8_t dma_buf[256] __attribute__((section(".ccmram"))); // SAI LẦM KHI DÙNG VỚI DMA!
> ```
> Ngay khi bật Stream, phần cứng DMA sẽ bị lỗi truy cập bus, cờ báo lỗi truyền `TEIF` (Transfer Error Interrupt Flag) lập tức bật lên mức 1, và Stream sẽ tự động tắt ngay lập tức mà không truyền được bất kỳ byte dữ liệu nào!

---

### D.2.3 Cấu trúc một Stream: PAR, M0AR và NDTR

Mỗi Stream DMA được trang bị ba thanh ghi then chốt quyết định vị trí và số lượng dữ liệu:

```
                            CẤU TRÚC PHẦN CỨNG MỘT STREAM DMA
  ┌────────────────────────────────────────────────────────────────────────┐
  │ CHSEL[2:0] ──> [ MUX 8-to-1 ] <── 8 Kênh yêu cầu ngoại vi (Channel 0..7)│
  └───────────────────────┬────────────────────────────────────────────────┘
                          ▼
               ┌──────────────────────┐
               │    BỘ PHÂN XỬ        │ <── Mức ưu tiên phần mềm PL[1:0]
               │     (ARBITER)        │ <── Số thứ tự Stream phần cứng (0 > 1 > .. > 7)
               └──────────┬───────────┘
                          │
         ┌────────────────┴────────────────┬────────────────┐
         ▼                                 ▼                ▼
  ┌──────────────┐                  ┌──────────────┐ ┌──────────────┐
  │   DMA_SxPAR  │                  │  DMA_SxM0AR  │ │  DMA_SxM1AR  │
  │ Địa chỉ      │                  │ Địa chỉ      │ │ Địa chỉ      │
  │ Ngoại vi     │                  │ Bộ nhớ 0     │ │ Bộ nhớ 1     │
  └──────┬───────┘                  └──────┬───────┘ └──────┬───────┘
         │                                 │                │
         ▼                                 ▼                ▼
  [ Cổng Ngoại vi ]                [ BỘ ĐỆM FIFO 4 TỪ ]  [ Cổng Bộ nhớ ]
         │                         [     (16 BYTES)   ]         │
         │                         └───────┬──────────┘         │
         │                                 ▼                    │
         └───────────── DMA_SxNDTR ────────┴────────────────────┘
                       Bộ đếm số phần tử còn lại (16-bit: 1 .. 65535)
```
*Hình D.3 – Cấu trúc chi tiết một Stream DMA (Tham khảo RM0090).*

1. **`DMA_SxPAR` (Peripheral Address Register - 32 bit):**
   - Chứa địa chỉ cơ sở của thanh ghi dữ liệu ngoại vi (ví dụ: `(uint32_t)&ADC1->DR`, `(uint32_t)&USART1->DR`, `(uint32_t)&GPIOA->BSRR`).
   - Trong chế độ truyền Memory-to-Memory, thanh ghi `PAR` được sử dụng để chứa **địa chỉ của vùng nhớ nguồn (Source)**.
2. **`DMA_SxM0AR` (Memory 0 Address Register - 32 bit):**
   - Chứa địa chỉ cơ sở của vùng nhớ trong SRAM hoặc Flash.
   - Trong chế độ truyền Memory-to-Memory, thanh ghi `M0AR` đóng vai trò là **địa chỉ của vùng nhớ đích (Destination)**.
   - Nếu sử dụng chế độ đệm đôi (Double Buffer Mode, bit `DBM = 1`), thanh ghi `DMA_SxM1AR` sẽ được dùng kết hợp làm bộ đệm thứ hai luân phiên.
3. **`DMA_SxNDTR` (Number of Data to Transfer Register - 16 bit):**
   - Chứa số lượng phần tử dữ liệu cần truyền (giá trị nạp từ $1$ đến $65535$).
   - Sau mỗi lần truyền thành công một phần tử, phần cứng DMA tự động giảm giá trị thanh ghi này đi 1 đơn vị. Khi `NDTR` giảm về $0$, quá trình truyền khối dữ liệu hoàn tất.

> [!IMPORTANT] **Quy tắc vàng về đơn vị của thanh ghi NDTR:**
> Thanh ghi `NDTR` đếm **số lượng phần tử dữ liệu**, hoàn toàn **không đếm số lượng byte**!
> Kích thước thực tế của một phần tử dữ liệu được quy định bởi độ rộng phía ngoại vi (`PSIZE`).
> - Nếu `PSIZE = Byte (8-bit)`: `NDTR = 100` tương ứng truyền đúng $100\text{ byte}$.
> - Nếu `PSIZE = Half-Word (16-bit)`: `NDTR = 100` tương ứng truyền $100 \times 2 = 200\text{ byte}$.
> - Nếu `PSIZE = Word (32-bit)`: `NDTR = 100` tương ứng truyền $100 \times 4 = 400\text{ byte}$.

---

### D.2.4 Mức ưu tiên và Bộ phân xử (Arbiter)

Khi nhiều Stream thuộc cùng một bộ điều khiển DMA cùng nhận được yêu cầu truyền dữ liệu đồng thời, bộ phân xử phần cứng (Arbiter) sẽ quyết định quyền chiếm bus theo trình tự hai bước:

1. **Ưu tiên phần mềm (Software Priority):** Được cấu hình thông qua 2 bit `PL[1:0]` (Priority Level) trong thanh ghi `DMA_SxCR`:
   - `00`: Thấp (Low).
   - `01`: Trung bình (Medium).
   - `10`: Cao (High).
   - `11`: Rất cao (Very High).
2. **Ưu tiên phần cứng (Hardware Priority):** Nếu hai hoặc nhiều Stream có cùng mức ưu tiên phần mềm, Stream nào có **chỉ số số học nhỏ hơn sẽ được ưu tiên phục vụ trước** (`Stream 0` có quyền ưu tiên cao nhất, kế tiếp là `Stream 1`, ..., thấp nhất là `Stream 7`).

---

### D.2.5 Direct Mode, FIFO Mode và Độ rộng dữ liệu

Mỗi Stream DMA được trang bị riêng một bộ đệm hàng đợi **FIFO (First-In First-Out) dung lượng 4 từ (tương đương 16 byte)**. Stream có thể vận hành ở một trong hai chế độ:

1. **Chế độ trực tiếp (Direct Mode - bit `DMDIS = 0` trong `DMA_SxFCR`):**
   - Bộ đệm FIFO bị vô hiệu hóa. Dữ liệu đọc từ nguồn sẽ được đẩy thẳng sang đích ngay trong chu kỳ bus kế tiếp.
   - Ở chế độ này, độ rộng dữ liệu phía bộ nhớ (`MSIZE`) tự động bị phần cứng ép buộc phải bằng độ rộng dữ liệu phía ngoại vi (`PSIZE`).
   - Đây là chế độ mặc định, đơn giản, phản ứng tức thì, cực kỳ tối ưu cho các ngoại vi đơn lẻ như ADC, DAC, USART.
2. **Chế độ FIFO (FIFO Mode - bit `DMDIS = 1` trong `DMA_SxFCR`):**
   - Dữ liệu được gom vào FIFO cho đến khi đạt ngưỡng cấu hình `FTH[1:0]` ($1/4, 1/2, 3/4$ hoặc Đầy FIFO) rồi mới xuất ra bus theo từng khối.
   - Cho phép truyền dữ liệu dạng cụm (Burst Transfer: 4, 8 hoặc 16 nhịp liên tiếp) nhằm tối ưu băng thông bus AHB.
   - Cho phép chuyển đổi linh hoạt độ rộng dữ liệu giữa nguồn và đích (ví dụ: gom 4 lần đọc ngoại vi 8-bit thành 1 lần ghi vào RAM 32-bit).
   - **Bắt buộc phải bật chế độ FIFO khi thực hiện truyền Memory-to-Memory**.

Độ rộng dữ liệu được cấu hình độc lập cho hai phía trong thanh ghi `DMA_SxCR`:
- `PSIZE[1:0]`: `00` = Byte (8 bit), `01` = Half-Word (16 bit), `10` = Word (32 bit).
- `MSIZE[1:0]`: `00` = Byte (8 bit), `01` = Half-Word (16 bit), `10` = Word (32 bit).

Độ rộng cấu hình **bắt buộc phải khớp hoàn toàn với kiểu dữ liệu của mảng khai báo trong mã nguồn C**:
- Mảng `uint8_t[]` $\rightarrow$ Chọn `Byte` (8-bit).
- Mảng `uint16_t[]` $\rightarrow$ Chọn `Half-Word` (16-bit).
- Mảng `uint32_t[]` $\rightarrow$ Chọn `Word` (32-bit).

---

### D.2.6 Bảng ánh xạ yêu cầu ngoại vi (DMA Request Mapping)

Mỗi ngoại vi trên STM32F407 chỉ được nối cứng với một số Stream và Channel xác định trước. Bảng D.4 tổng hợp ánh xạ cho các ngoại vi trọng tâm được giảng dạy trong bộ giáo trình này:

#### Bảng D.4 – Ánh xạ Stream và Channel của các ngoại vi trọng tâm (Trích RM0090)

| Ngoại vi và Tín hiệu yêu cầu | Bộ điều khiển DMA | Stream hợp lệ | Channel hợp lệ |
|---|:---:|---|:---:|
| **ADC1** | **DMA2** | Stream 0 hoặc Stream 4 | Channel 0 |
| **ADC2** | **DMA2** | Stream 2 hoặc Stream 3 | Channel 1 |
| **ADC3** | **DMA2** | Stream 0 hoặc Stream 1 | Channel 2 |
| **DAC1 (Kênh 1 - PA4)** | **DMA1** | Stream 5 | Channel 7 |
| **DAC2 (Kênh 2 - PA5)** | **DMA1** | Stream 6 | Channel 7 |
| **USART1 RX** | **DMA2** | Stream 2 hoặc Stream 5 | Channel 4 |
| **USART1 TX** | **DMA2** | Stream 7 | Channel 4 |
| **USART2 RX** | **DMA1** | Stream 5 | Channel 4 |
| **USART2 TX** | **DMA1** | Stream 6 | Channel 4 |
| **USART3 RX** | **DMA1** | Stream 1 | Channel 4 |
| **USART3 TX** | **DMA1** | Stream 3 | Channel 4 |
| **SPI1 RX / TX** | **DMA2** | RX: Stream 0 hoặc 2 / TX: Stream 3 hoặc 5 | Channel 3 |
| **SPI2 RX / TX** | **DMA1** | RX: Stream 3 / TX: Stream 4 | Channel 0 |
| **I2C1 RX / TX** | **DMA1** | RX: Stream 0 hoặc 5 / TX: Stream 6 hoặc 7 | Channel 1 |
| **TIM1 UP (Sự kiện tràn Timer 1)** | **DMA2** | Stream 5 | Channel 6 |
| **TIM2 UP (Sự kiện tràn Timer 2)** | **DMA1** | Stream 1 hoặc Stream 7 | Channel 3 |
| **TIM6 UP (Sự kiện tràn Timer 6)** | **DMA1** | Stream 1 | Channel 7 |
| **Memory-to-Memory (M2M)** | **DMA2** | **Bất kỳ Stream nào từ 0 đến 7** | **Không dùng Channel** |

---

## D.3 Hoạt động của DMA

### D.3.1 Trình tự một chu trình truyền dữ liệu chuẩn

Một chu trình thiết lập và vận hành truyền dữ liệu bằng DMA luôn tuân theo trình tự phần cứng nghiêm ngặt:

1. **Cấp xung nhịp:** Bật bit điều khiển xung nhịp cho bộ DMA tương ứng trong thanh ghi `RCC->AHB1ENR` (`RCC_AHB1ENR_DMA1EN` hoặc `RCC_AHB1ENR_DMA2EN`).
2. **Tắt Stream:** Xóa bit `EN = 0` trong thanh ghi `DMA_SxCR` và **bắt buộc phải chờ trong vòng lặp cho đến khi bit `EN` thực sự đọc về 0**. Hành động này đảm bảo luồng truyền trước đó (nếu có) đã dừng hẳn.
3. **Xóa cờ trạng thái cũ:** Ghi giá trị 1 vào các bit cờ tương ứng trong thanh ghi xóa cờ `DMA_LIFCR` (dành cho Stream 0..3) hoặc `DMA_HIFCR` (dành cho Stream 4..7).
4. **Nạp địa chỉ và kích thước:**
   - Ghi địa chỉ thanh ghi ngoại vi vào `DMA_SxPAR`.
   - Ghi địa chỉ bộ nhớ RAM vào `DMA_SxM0AR`.
   - Ghi số lượng phần tử cần chuyển vào `DMA_SxNDTR`.
5. **Cấu hình thanh ghi điều khiển `DMA_SxCR`:**
   - Chọn Channel qua trường `CHSEL[2:0]`.
   - Chọn hướng truyền `DIR[1:0]` (00: P→M, 01: M→P, 10: M→M).
   - Chọn chế độ tăng địa chỉ: `MINC = 1` (địa chỉ RAM tăng dần sau mỗi phần tử), `PINC = 0` (địa chỉ ngoại vi cố định).
   - Chọn độ rộng dữ liệu `PSIZE` và `MSIZE`.
   - Chọn chế độ Normal (`CIRC = 0`) hoặc Circular (`CIRC = 1`).
   - Thiết lập mức ưu tiên `PL[1:0]` và cho phép các nguồn ngắt mong muốn (`TCIE`, `HTIE`, `TEIE`).
6. **Kích hoạt Stream:** Ghi bit `EN = 1` trong thanh ghi `DMA_SxCR`.
7. **Bật tín hiệu yêu cầu DMA phía ngoại vi:** Cấu hình bit cho phép DMA trong thanh ghi của ngoại vi tương ứng (Ví dụ: bit `UDE` trong `TIMx_DIER`, bit `DMAR` / `DMAT` trong `USART_CR3`, bit `DMA` trong `ADC_CR2`).
8. **Thực thi truyền:** Mỗi khi ngoại vi phát sinh yêu cầu, DMA tự động chuyển một phần tử và giảm `NDTR` đi 1. Khi `NDTR = 0`, DMA bật cờ báo hoàn tất `TCIF`. Ở chế độ Normal, Stream sẽ tự động tắt (`EN = 0`); ở chế độ Circular, Stream sẽ tự động nạp lại giá trị ban đầu cho `NDTR` và tiếp tục chạy vòng tròn.

---

### D.3.2 Chế độ Normal và Chế độ Circular

```
                     SO SÁNH CHẾ ĐỘ NORMAL VÀ CHẾ ĐỘ CIRCULAR
  ─────────────────────────────────────────────────────────────────────────────
  CHẾ ĐỘ NORMAL (Truyền một lần rồi dừng):
  [ Phần tử 0 ] ──> [ Phần tử 1 ] ──> ... ──> [ Phần tử N-1 ] ──> [ DỪNG ]
  (Con trỏ dừng ở cuối mảng, NDTR = 0, bit EN tự động nhảy về 0, bật cờ TCIF)
  ─────────────────────────────────────────────────────────────────────────────
  CHẾ ĐỘ CIRCULAR (Bộ đệm xoay vòng liên tục & Kỹ thuật Ping-Pong):
                 ┌──────────────────────────────────────┐
                 ▼                                      │ (Tự nạp lại NDTR)
        [ Nửa đầu bộ đệm: 0 .. N/2 - 1 ]                │
                 │                                      │
                 ▼ (Truyền xong nửa đầu ──> Bật cờ HTIF: CPU xử lý nửa đầu)
        [ Nửa sau bộ đệm: N/2 .. N - 1 ]                │
                 │                                      │
                 ▼ (Truyền xong cả mảng ──> Bật cờ TCIF: CPU xử lý nửa sau)
                 └──────────────────────────────────────┘
```
*Hình D.4 – Cơ chế hoạt động của chế độ Normal và chế độ Circular Ping-Pong.*

#### Bảng D.5 – So sánh giữa chế độ Normal và chế độ Circular

| Tiêu chí so sánh | Chế độ Normal (`CIRC = 0`) | Chế độ Circular (`CIRC = 1`) |
|---|---|---|
| **Hành vi khi NDTR = 0** | Stream tự động dừng hẳn, bit `EN` bị phần cứng kéo về 0, bật cờ `TCIF`. | Phần cứng tự động nạp lại giá trị ban đầu cho `NDTR`, bật cờ `TCIF` và tiếp tục truyền. |
| **Vị trí con trỏ bộ nhớ** | Dừng lại ở vị trí phần tử cuối cùng của mảng. | Tự động quay tròn về vị trí phần tử đầu tiên của mảng (`M0AR`). |
| **Ứng dụng tiêu biểu** | Gửi một chuỗi ký tự qua UART, chép một mảng bộ nhớ M2M, truyền một khung dữ liệu SPI. | Quét liên tục các kênh ADC, nhận dữ liệu UART bằng Ring Buffer, phát sóng tuần hoàn qua DAC. |
| **Cách khởi động lại** | Bắt buộc phải tắt Stream, nạp lại giá trị vào `NDTR` rồi mới bật `EN = 1`. | Không cần can thiệp, luồng truyền chạy mãi mãi cho đến khi phần mềm chủ động tắt. |

> [!TIP] **Kỹ thuật đệm đôi Ping-Pong (Double Buffering) với ngắt HTIF và TCIF:**
> Ở chế độ Circular, khi DMA đổ dữ liệu liên tục vào mảng, làm thế nào để CPU đọc dữ liệu ra mà không bị xung đột đọc - ghi (Race Condition)?
> Giải pháp chuẩn công nghiệp là tận dụng hai cờ ngắt:
> - **Cờ `HTIF` (Half Transfer Interrupt Flag):** Bật lên khi DMA vừa truyền xong **nửa đầu của bộ đệm**. Lúc này, DMA đang bắt đầu ghi vào nửa sau; CPU hoàn toàn an toàn để vào đọc và xử lý dữ liệu ở nửa đầu.
> - **Cờ `TCIF` (Transfer Complete Interrupt Flag):** Bật lên khi DMA vừa truyền xong **nửa sau của bộ đệm** và bắt đầu quay vòng lại đầu mảng. Lúc này, CPU tiến hành đọc và xử lý dữ liệu ở nửa sau.
> Kỹ thuật này giúp hệ thống xử lý luồng dữ liệu thời gian thực liên tục mà không bao giờ làm mất mẫu hay đọc nhầm dữ liệu đang bị ghi đè!

---

### D.3.3 Cờ trạng thái và Hệ thống ngắt DMA

Mỗi Stream DMA sở hữu 5 cờ trạng thái báo hiệu độc lập:

#### Bảng D.6 – Hệ thống cờ trạng thái và ngắt của một Stream DMA

| Ký hiệu cờ | Tên gọi tiếng Anh | Ý nghĩa chức năng | Bit cho phép ngắt tương ứng |
|:---:|---|---|:---:|
| **`TCIF`** | Transfer Complete Interrupt Flag | Báo hiệu đã truyền xong toàn bộ khối dữ liệu (`NDTR = 0`). | `TCIE` (bit 4 trong `DMA_SxCR`) |
| **`HTIF`** | Half Transfer Interrupt Flag | Báo hiệu đã truyền xong một nửa khối dữ liệu ban đầu. | `HTIE` (bit 3 trong `DMA_SxCR`) |
| **`TEIF`** | Transfer Error Interrupt Flag | Báo hiệu lỗi truy cập bus (truy cập địa chỉ không tồn tại hoặc vùng nhớ cấm CCM RAM). Khi gặp lỗi này, Stream tự động bị tắt. | `TEIE` (bit 2 trong `DMA_SxCR`) |
| **`DMEIF`**| Direct Mode Error Interrupt Flag | Báo hiệu lỗi xung đột truy cập trong chế độ Direct mode. | `DMEIE` (bit 1 trong `DMA_SxCR`) |
| **`FEIF`** | FIFO Error Interrupt Flag | Báo hiệu lỗi bộ đệm FIFO (tràn FIFO khi ghi hoặc cạn FIFO khi đọc). | `FEIE` (bit 7 trong `DMA_SxFCR`) |

Tất cả các cờ trạng thái của Stream 0 đến Stream 3 được gom chung vào thanh ghi trạng thái thấp `DMA_LISR`, còn Stream 4 đến Stream 7 nằm trong thanh ghi trạng thái cao `DMA_HISR`. 

Để xóa bất kỳ cờ nào, lập trình viên **ghi giá trị 1** vào bit tương ứng trong thanh ghi xóa cờ `DMA_LIFCR` hoặc `DMA_HIFCR`.

---

## D.4 Thanh ghi DMA và lập trình bằng CMSIS

### D.4.1 Tổng hợp các thanh ghi điều khiển

Địa chỉ cơ sở của hai bộ điều khiển DMA trên bus AHB1:
- `DMA1_BASE = 0x4002 6000`
- `DMA2_BASE = 0x4002 6400`

#### Bảng D.7 – Các thanh ghi của bộ điều khiển DMA STM32F407

| Tên thanh ghi | Địa chỉ Offset | Chức năng kỹ thuật |
|---|:---:|---|
| **`DMA_LISR`** | `0x00` | Thanh ghi trạng thái ngắt cho Stream 0 đến Stream 3 (Chỉ đọc) |
| **`DMA_HISR`** | `0x04` | Thanh ghi trạng thái ngắt cho Stream 4 đến Stream 7 (Chỉ đọc) |
| **`DMA_LIFCR`**| `0x08` | Thanh ghi xóa cờ ngắt cho Stream 0 đến Stream 3 (Ghi 1 để xóa) |
| **`DMA_HIFCR`**| `0x0C` | Thanh ghi xóa cờ ngắt cho Stream 4 đến Stream 7 (Ghi 1 để xóa) |
| **`DMA_SxCR`** | `0x10 + 0x18 * x` | Thanh ghi cấu hình và điều khiển luồng của Stream `x` |
| **`DMA_SxNDTR`**| `0x14 + 0x18 * x` | Thanh ghi số lượng phần tử dữ liệu cần truyền của Stream `x` |
| **`DMA_SxPAR`** | `0x18 + 0x18 * x` | Thanh ghi địa chỉ ngoại vi của Stream `x` |
| **`DMA_SxM0AR`**| `0x1C + 0x18 * x` | Thanh ghi địa chỉ bộ nhớ 0 của Stream `x` |
| **`DMA_SxM1AR`**| `0x20 + 0x18 * x` | Thanh ghi địa chỉ bộ nhớ 1 của Stream `x` (Dùng cho đệm đôi) |
| **`DMA_SxFCR`** | `0x24 + 0x18 * x` | Thanh ghi điều khiển và trạng thái bộ đệm FIFO của Stream `x` |

Mỗi Stream chiếm đúng 6 bit cờ trong thanh ghi `LISR`/`HISR` theo thứ tự: `FEIF` (bit 0), bit để dành (bit 1), `DMEIF` (bit 2), `TEIF` (bit 3), `HTIF` (bit 4), `TCIF` (bit 5). 
Mặt nạ nhị phân để xóa toàn bộ tất cả các cờ của Stream 0 là `0x3D` (nhị phân `0011 1101b`).

#### Bảng D.8 – Ý nghĩa các trường bit trong thanh ghi điều khiển `DMA_SxCR`

| Vị trí Bit | Tên trường | Ý nghĩa cấu hình |
|:---:|:---:|---|
| **0** | `EN` | Bật/tắt Stream: `0` = Tắt Stream; `1` = Bật Stream bắt đầu truyền. |
| **1** | `DMEIE` | Cho phép phát sinh ngắt khi có lỗi Direct Mode. |
| **2** | `TEIE` | Cho phép phát sinh ngắt khi xảy ra lỗi truyền dữ liệu (Transfer Error). |
| **3** | `HTIE` | Cho phép phát sinh ngắt khi truyền được một nửa khối dữ liệu (Half Transfer). |
| **4** | `TCIE` | Cho phép phát sinh ngắt khi hoàn tất toàn bộ khối dữ liệu (Transfer Complete). |
| **5** | `PFCTRL` | Thiết bị điều khiển luồng: `0` = DMA điều khiển luồng; `1` = Ngoại vi điều khiển. |
| **7:6** | `DIR[1:0]` | Hướng truyền dữ liệu: `00` = P→M; `01` = M→P; `10` = M→M. |
| **8** | `CIRC` | Chế độ xoay vòng: `0` = Chế độ Normal; `1` = Chế độ Circular. |
| **9** | `PINC` | Chế độ tăng địa chỉ ngoại vi: `0` = Cố định địa chỉ; `1` = Tự tăng sau mỗi phần tử. |
| **10** | `MINC` | Chế độ tăng địa chỉ bộ nhớ: `0` = Cố định địa chỉ; `1` = Tự tăng sau mỗi phần tử. |
| **12:11** | `PSIZE[1:0]`| Độ rộng dữ liệu ngoại vi: `00` = 8-bit (Byte); `01` = 16-bit; `10` = 32-bit (Word). |
| **14:13** | `MSIZE[1:0]`| Độ rộng dữ liệu bộ nhớ: `00` = 8-bit (Byte); `01` = 16-bit; `10` = 32-bit (Word). |
| **17:16** | `PL[1:0]` | Mức ưu tiên phần mềm: `00` = Low; `01` = Medium; `10` = High; `11` = Very High. |
| **18** | `DBM` | Chế độ đệm đôi (Double Buffer Mode): `0` = Tắt; `1` = Bật dùng M0AR và M1AR. |
| **27:25** | `CHSEL[2:0]`| Lựa chọn Channel phần cứng từ `Channel 0` đến `Channel 7`. |

---

### D.4.2 Ví dụ: Sao chép bộ nhớ sang bộ nhớ (M2M) thuần thanh ghi CMSIS

Đoạn mã sau sử dụng `DMA2_Stream0` để sao chép một mảng gồm $256$ phần tử kiểu 32-bit (`uint32_t`) từ vùng nhớ nguồn `src` sang vùng nhớ đích `dst` trong SRAM:

```c
#include "stm32f4xx.h"

#define N_WORDS 256

/* Hai mảng đệm được cấp phát an toàn trong vùng nhớ SRAM1 */
static uint32_t src[N_WORDS];
static uint32_t dst[N_WORDS];

void DMA2_M2M_Copy_BareMetal(void)
{
    /* 1. Cấp xung nhịp hoạt động cho bộ điều khiển DMA2 */
    RCC->AHB1ENR |= RCC_AHB1ENR_DMA2EN;

    /* 2. Tắt Stream 0 và chờ cờ EN thực sự về 0 */
    DMA2_Stream0->CR &= ~DMA_SxCR_EN;
    while (DMA2_Stream0->CR & DMA_SxCR_EN)
    {
        /* Chờ phần cứng dừng hoàn toàn luồng truyền */
    }

    /* 3. Xóa sạch mọi cờ trạng thái cũ của Stream 0 (Mặt nạ 0x3D) */
    DMA2->LIFCR = (DMA_LIFCR_CTCIF0  | 
                   DMA_LIFCR_CHTIF0  | 
                   DMA_LIFCR_CTEIF0  | 
                   DMA_LIFCR_CDMEIF0 | 
                   DMA_LIFCR_CFEIF0);

    /* 4. Thiết lập địa chỉ nguồn (PAR), địa chỉ đích (M0AR) và số phần tử (NDTR) */
    DMA2_Stream0->PAR  = (uint32_t)src;     // Trong M2M: PAR là địa chỉ nguồn
    DMA2_Stream0->M0AR = (uint32_t)dst;     // Trong M2M: M0AR là địa chỉ đích
    DMA2_Stream0->NDTR = N_WORDS;           // Số phần tử 32-bit cần truyền

    /* 5. Cấu hình thanh ghi CR:
          - DIR = 10 (Memory-to-Memory)
          - PINC = 1, MINC = 1 (Tăng con trỏ cả hai phía sau mỗi phần tử)
          - PSIZE = 10, MSIZE = 10 (Độ rộng dữ liệu 32-bit Word)
          - PL = 01 (Mức ưu tiên Medium) */
    DMA2_Stream0->CR = (2U << DMA_SxCR_DIR_Pos)   |
                       DMA_SxCR_PINC              |
                       DMA_SxCR_MINC              |
                       (2U << DMA_SxCR_PSIZE_Pos) |
                       (2U << DMA_SxCR_MSIZE_Pos) |
                       (1U << DMA_SxCR_PL_Pos);

    /* 6. Bật bộ đệm FIFO (DMDIS = 1) và đặt ngưỡng kích hoạt Full (FTH = 11b)
          Lưu ý: Chế độ Memory-to-Memory BẮT BUỘC phải bật chế độ FIFO */
    DMA2_Stream0->FCR = DMA_SxFCR_DMDIS | (3U << DMA_SxFCR_FTH_Pos);

    /* 7. Kích hoạt Stream: Trong chế độ M2M, DMA tự động chạy ngay mà không cần ngoại vi kích hoạt */
    DMA2_Stream0->CR |= DMA_SxCR_EN;

    /* 8. Chờ cờ truyền hoàn tất (TCIF0) trong thanh ghi LISR */
    while (!(DMA2->LISR & DMA_LISR_TCIF0))
    {
        /* CPU có thể làm việc khác ở đây nếu không dùng vòng lặp chờ */
    }

    /* 9. Xóa cờ hoàn tất sau khi truyền xong */
    DMA2->LIFCR = DMA_LIFCR_CTCIF0;
}
```

---

## D.5 Lập trình DMA bằng thư viện HAL

### D.5.1 Cấu trúc dữ liệu `DMA_HandleTypeDef`

Thư viện chuẩn HAL trừu tượng hóa việc quản lý một Stream thông qua cấu trúc `DMA_HandleTypeDef`:

```c
typedef struct __DMA_HandleTypeDef
{
    DMA_Stream_TypeDef         *Instance;    /* Trỏ tới Stream phần cứng (ví dụ DMA2_Stream0) */
    DMA_InitTypeDef            Init;        /* Cấu trúc chứa toàn bộ tham số cấu hình */
    HAL_LockTypeDef            Lock;        /* Cơ chế khóa tài nguyên chống xung đột */
    __IO HAL_DMA_StateTypeDef  State;       /* Trạng thái hoạt động hiện tại của DMA */
    void                       *Parent;     /* Con trỏ ngược trỏ về handle của ngoại vi sở hữu */
    
    /* Các con trỏ hàm Callback xử lý ngắt */
    void (* XferCpltCallback)(struct __DMA_HandleTypeDef * hdma);     /* Gọi khi xong cả khối (TC) */
    void (* XferHalfCpltCallback)(struct __DMA_HandleTypeDef * hdma); /* Gọi khi xong nửa khối (HT) */
    void (* XferErrorCallback)(struct __DMA_HandleTypeDef * hdma);    /* Gọi khi phát sinh lỗi (TE) */
    void (* XferAbortCallback)(struct __DMA_HandleTypeDef * hdma);    /* Gọi khi hủy luồng truyền */
} DMA_HandleTypeDef;
```

Cấu trúc cấu hình `DMA_InitTypeDef` bao gồm các trường:

```c
typedef struct
{
    uint32_t Channel;              /* DMA_CHANNEL_0 .. DMA_CHANNEL_7 */
    uint32_t Direction;            /* DMA_PERIPH_TO_MEMORY, DMA_MEMORY_TO_PERIPH, DMA_MEMORY_TO_MEMORY */
    uint32_t PeriphInc;            /* DMA_PINC_ENABLE hoặc DMA_PINC_DISABLE */
    uint32_t MemInc;               /* DMA_MINC_ENABLE hoặc DMA_MINC_DISABLE */
    uint32_t PeriphDataAlignment;  /* DMA_PDATAALIGN_BYTE, _HALFWORD, _WORD */
    uint32_t MemDataAlignment;     /* DMA_MDATAALIGN_BYTE, _HALFWORD, _WORD */
    uint32_t Mode;                 /* DMA_NORMAL hoặc DMA_CIRCULAR */
    uint32_t Priority;             /* DMA_PRIORITY_LOW, _MEDIUM, _HIGH, _VERY_HIGH */
    uint32_t FIFOMode;             /* DMA_FIFOMODE_DISABLE (Direct) hoặc DMA_FIFOMODE_ENABLE */
    uint32_t FIFOThreshold;        /* DMA_FIFO_THRESHOLD_1QUARTERFULL .. _FULL */
    uint32_t MemBurst;             /* DMA_MBURST_SINGLE, _INC4, _INC8, _INC16 */
    uint32_t PeriphBurst;          /* DMA_PBURST_SINGLE, _INC4, _INC8, _INC16 */
} DMA_InitTypeDef;
```

---

### D.5.2 Các hàm API HAL cốt lõi

#### Bảng D.9 – Danh mục các hàm API thư viện HAL điều khiển DMA

| Tên hàm API HAL | Chức năng kỹ thuật | Lưu ý khi áp dụng |
|---|---|---|
| **`HAL_DMA_Init(&hdma)`** | Khởi tạo phần cứng Stream theo cấu trúc `hdma->Init`. | Bắt buộc phải bật xung nhịp RCC DMA trước khi gọi hàm này. |
| **`HAL_DMA_DeInit(&hdma)`** | Đưa các thanh ghi của Stream về trạng thái mặc định ban đầu. | Thường gọi trong hàm `HAL_..._MspDeInit()`. |
| **`HAL_DMA_Start(&hdma, src, dst, len)`** | Khởi động luồng truyền DMA ở chế độ Polling (không ngắt). | `len` là số phần tử nạp vào thanh ghi `NDTR`. |
| **`HAL_DMA_Start_IT(&hdma, src, dst, len)`** | Khởi động luồng truyền DMA và tự động kích hoạt các ngắt `TCIE`, `HTIE`, `TEIE`. | Cần cấu hình NVIC và gọi hàm xử lý ngắt `HAL_DMA_IRQHandler()`. |
| **`HAL_DMA_PollForTransfer(&hdma, Level, Timeout)`** | Chờ luồng truyền hoàn tất bằng phương pháp Polling chặn. | `Level`: `HAL_DMA_FULL_TRANSFER` hoặc `HAL_DMA_HALF_TRANSFER`. |
| **`HAL_DMA_Abort(&hdma)`** | Dừng khẩn cấp luồng truyền dữ liệu đang chạy. | Hàm sẽ vô hiệu hóa Stream và chờ bit `EN` về 0 an toàn. |
| **`HAL_DMA_IRQHandler(&hdma)`** | Hàm xử lý ngắt chuẩn của HAL: kiểm tra cờ, xóa cờ và gọi các hàm Callback. | Đặt bên trong hàm ngắt véc-tơ `DMAx_StreamY_IRQHandler()`. |
| **`HAL_DMA_GetState(&hdma)`** | Đọc trạng thái vận hành hiện thời của Stream. | Trả về `HAL_DMA_STATE_READY`, `_BUSY`, `_ERROR`,... |

Khi một ngoại vi (như ADC, UART, SPI) liên kết với một kênh DMA, ta sử dụng macro chuẩn **`__HAL_LINKDMA`** để gắn kết hai cấu trúc handle lại với nhau:

```c
/* Gắn kết kênh DMA1 Stream 5 với bộ phát DAC Channel 1 */
__HAL_LINKDMA(&hdac, DMA_Handle1, hdma_dac1);
/* Macro trên tương đương với hai phép gán:
   hdac.DMA_Handle1 = &hdma_dac1;
   hdma_dac1.Parent = &hdac; */
```

#### Bảng D.10 – Hệ thống Macro thao tác nhanh thanh ghi DMA

| Tên Macro HAL | Chức năng thao tác trực tiếp |
|---|---|
| **`__HAL_DMA_ENABLE(&hdma)`** | Kích hoạt Stream hoạt động (ghi bit `EN = 1`). |
| **`__HAL_DMA_DISABLE(&hdma)`** | Vô hiệu hóa Stream (xóa bit `EN = 0`). |
| **`__HAL_DMA_GET_COUNTER(&hdma)`** | Đọc giá trị tức thời của thanh ghi đếm `NDTR` (biết số phần tử còn lại). |
| **`__HAL_DMA_SET_COUNTER(&hdma, n)`** | Ghi giá trị số phần tử mới vào thanh ghi `NDTR` (khi Stream đang tắt). |
| **`__HAL_DMA_GET_FLAG(&hdma, flag)`** | Đọc trạng thái cờ phần cứng (ví dụ `__HAL_DMA_GET_TC_FLAG_INDEX(&hdma)`). |
| **`__HAL_DMA_CLEAR_FLAG(&hdma, flag)`** | Xóa cờ trạng thái phần cứng tương ứng. |
| **`__HAL_DMA_ENABLE_IT(&hdma, it)`** | Cho phép nguồn ngắt cụ thể (`DMA_IT_TC`, `DMA_IT_HT`, `DMA_IT_TE`). |
| **`__HAL_DMA_DISABLE_IT(&hdma, it)`** | Tắt nguồn ngắt tương ứng. |

---

## D.6 Các bài ứng dụng thực chiến

Hai bài ứng dụng sau đây được thiết kế tối ưu trên **kit STM32F407VET6 (F4VE Black Board)**, hoàn toàn không cần cắm thêm bất kỳ linh kiện bên ngoài nào:
- **LED D1:** Chân `PA6` (Nối Anode lên 3.3V, tích cực mức Thấp: Mức 0 = BẬT, Mức 1 = TẮT).
- **LED D3:** Chân `PA7` (Nối Anode lên 3.3V, tích cực mức Thấp: Mức 0 = BẬT, Mức 1 = TẮT).

---

### D.6.1 Ứng dụng 1: Chép mảng bằng DMA và so sánh hiệu năng chu kỳ lệnh với `memcpy()`

**Mục tiêu kỹ thuật:**
Sao chép khối dữ liệu $1024$ phần tử 32-bit ($4\text{ KB}$) từ mảng nguồn `src_buf` sang mảng đích `dst_buf` trong SRAM bằng hai cách: hàm phần mềm chuẩn `memcpy()` và khối phần cứng `DMA2_Stream0`. Đo đạc số chu kỳ xung nhịp CPU chính xác bằng bộ đếm chu kỳ `DWT->CYCCNT` (Data Watchpoint and Trace). Nếu dữ liệu đích sau khi sao chép khớp hoàn toàn với nguồn (`memcmp() == 0`), bật sáng LED D1; nếu sai sót dữ liệu, bật sáng LED D3 báo lỗi.

```c
#include "stm32f4xx_hal.h"
#include <string.h>

#define BUF_SIZE 1024

/* Cấp phát mảng trong vùng nhớ SRAM1 */
static uint32_t src_buf[BUF_SIZE];
static uint32_t dst_buf[BUF_SIZE];

DMA_HandleTypeDef hdma_m2m;
volatile uint8_t dma_done = 0;

/* Callback được gọi tự động khi DMA truyền xong cả khối (Ngắt TCIF) */
static void DMA_TransferComplete(DMA_HandleTypeDef *hdma)
{
    dma_done = 1;
}

void MX_DMA_M2M_Init(void)
{
    /* 1. Bật clock DMA2 */
    __HAL_RCC_DMA2_CLK_ENABLE();

    /* 2. Cấu hình luồng M2M trên DMA2 Stream 0 */
    hdma_m2m.Instance                 = DMA2_Stream0;
    hdma_m2m.Init.Channel             = DMA_CHANNEL_0; // Không có ý nghĩa trong M2M
    hdma_m2m.Init.Direction           = DMA_MEMORY_TO_MEMORY;
    hdma_m2m.Init.PeriphInc           = DMA_PINC_ENABLE; // Địa chỉ nguồn tăng dần
    hdma_m2m.Init.MemInc              = DMA_MINC_ENABLE; // Địa chỉ đích tăng dần
    hdma_m2m.Init.PeriphDataAlignment = DMA_PDATAALIGN_WORD; // 32-bit
    hdma_m2m.Init.MemDataAlignment    = DMA_MDATAALIGN_WORD;    // 32-bit
    hdma_m2m.Init.Mode                = DMA_NORMAL;      // M2M bắt buộc Normal
    hdma_m2m.Init.Priority            = DMA_PRIORITY_LOW;
    hdma_m2m.Init.FIFOMode            = DMA_FIFOMODE_ENABLE; // M2M bắt buộc FIFO
    hdma_m2m.Init.FIFOThreshold       = DMA_FIFO_THRESHOLD_FULL;
    hdma_m2m.Init.MemBurst            = DMA_MBURST_SINGLE;
    hdma_m2m.Init.PeriphBurst         = DMA_PBURST_SINGLE;

    HAL_DMA_Init(&hdma_m2m);

    /* Đăng ký hàm Callback khi hoàn tất */
    hdma_m2m.XferCpltCallback = DMA_TransferComplete;

    /* 3. Cấu hình NVIC phục vụ ngắt DMA2 Stream 0 */
    HAL_NVIC_SetPriority(DMA2_Stream0_IRQn, 1, 0);
    HAL_NVIC_EnableIRQ(DMA2_Stream0_IRQn);
}

void DMA2_Stream0_IRQHandler(void)
{
    /* Gọi hàm xử lý ngắt chuẩn của HAL (tự động xóa cờ và kích hoạt Callback) */
    HAL_DMA_IRQHandler(&hdma_m2m);
}

int main(void)
{
    HAL_Init();
    /* Khởi tạo xung nhịp hệ thống 168 MHz */
    SystemClock_Config();

    /* Cấu hình chân PA6 (LED D1) và PA7 (LED D3) ngõ ra Push-Pull, mặc định tắt (Mức 1) */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    GPIO_InitTypeDef GPIO_InitStruct = {0};
    GPIO_InitStruct.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);

    MX_DMA_M2M_Init();

    /* Khởi tạo dữ liệu mẫu cho mảng nguồn */
    for (int i = 0; i < BUF_SIZE; i++)
    {
        src_buf[i] = 0xA5000000U + i;
    }

    /* Kích hoạt bộ đếm chu kỳ lệnh DWT (Data Watchpoint and Trace) */
    CoreDebug->DEMCR |= CoreDebug_DEMCR_TRCENA_Msk;
    DWT->CYCCNT = 0;
    DWT->CTRL |= DWT_CTRL_CYCCNTENA_Msk;

    /* CÁCH 1: Sao chép bằng hàm phần mềm memcpy() (CPU tự thực hiện hoàn toàn) */
    uint32_t t0 = DWT->CYCCNT;
    memcpy(dst_buf, src_buf, sizeof(src_buf));
    uint32_t cycles_cpu = DWT->CYCCNT - t0;

    /* CÁCH 2: Sao chép bằng DMA phần cứng */
    memset(dst_buf, 0, sizeof(dst_buf));
    t0 = DWT->CYCCNT;
    
    /* Bắt đầu kích hoạt DMA chạy có ngắt */
    HAL_DMA_Start_IT(&hdma_m2m, (uint32_t)src_buf, (uint32_t)dst_buf, BUF_SIZE);
    uint32_t cycles_start = DWT->CYCCNT - t0; // Thời gian CPU tốn để cấu hình/kích hoạt DMA

    /* Trong khi DMA đang tự chạy ngầm dưới phần cứng, CPU có thể làm việc khác.
       Ở đây mô phỏng bằng vòng lặp chờ cờ hoàn tất */
    while (!dma_done)
    {
        /* CPU có thể làm tính toán hoặc xử lý logic tại đây */
    }
    uint32_t cycles_total = DWT->CYCCNT - t0; // Tổng thời gian từ lúc bắt đầu tới khi xong

    /* Ngăn trình biên dịch tối ưu hóa loại bỏ biến đo đạc (để xem qua Live Expressions) */
    (void)cycles_cpu;
    (void)cycles_start;
    (void)cycles_total;

    /* Kiểm tra tính toàn vẹn của dữ liệu đích */
    if (memcmp(dst_buf, src_buf, sizeof(src_buf)) == 0)
    {
        /* BẬT LED D1 (Mức 0): Dữ liệu chính xác 100% */
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET);
    }
    else
    {
        /* BẬT LED D3 (Mức 0): Lỗi sao chép dữ liệu */
        HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET);
    }

    while (1)
    {
        /* Chương trình kết thúc thành công */
    }
}
```

**Phân tích kết quả thực nghiệm:**
Khi nạp và chạy trên kit STM32F407VET6 ở xung nhịp $168\text{ MHz}$, quan sát cửa sổ **Live Expressions** trong STM32CubeIDE:
- `cycles_cpu`: Tiêu tốn khoảng vài nghìn chu kỳ xung nhịp CPU liên tục.
- `cycles_start`: Chỉ tốn khoảng vài chục chu kỳ xung nhịp (chỉ là vài lệnh ghi thanh ghi để ra lệnh cho DMA bắt đầu). Sau thời điểm này, CPU được giải phóng tải hoàn toàn!
- **Ý nghĩa sư phạm:** Giá trị tổng thời gian `cycles_total` của DMA không nhất thiết phải nhỏ hơn `memcpy()` (vì DMA phải tranh chấp bus với CPU qua Arbiter). Tuy nhiên, **giá trị cốt lõi của DMA là giải phóng 100% năng lực tính toán của CPU**: trong suốt thời gian truyền $4\text{ KB}$, CPU chỉ mất vài chục chu kỳ khởi động, thời gian còn lại CPU có thể tính toán hàng nghìn phép toán khác thay vì phải ngồi chép từng byte!

---

### D.6.2 Ứng dụng 2: Timer kích hoạt DMA đổi trạng thái LED luân phiên khi CPU nghỉ

**Yêu cầu kỹ thuật:**
Điều khiển hai đèn LED người dùng trên kit F4VE là LED D1 (PA6) và LED D3 (PA7) nhấp nháy luân phiên với chu kỳ đúng $0.5\text{ s}$ đổi trạng thái một lần. Yêu cầu đặc biệt: **Vòng lặp chính `while(1)` của CPU hoàn toàn rỗng và CPU được đưa vào chế độ ngủ bằng lệnh `__WFI()` (Wait For Interrupt); không một dòng lệnh nào của CPU được phép can thiệp vào việc đảo trạng thái LED**.

**Nguyên lý giải pháp:**
1. Bộ định thời `TIM1` tạo sự kiện cập nhật thời gian (Update Event - UEV) định kỳ đúng $0.5\text{ s}$ một lần.
2. Bit `UDE` trong `TIM1->DIER` được bật, biến mỗi sự kiện UEV thành một **tín hiệu yêu cầu DMA Request phần cứng**.
3. Tra cứu Bảng D.4, tín hiệu `TIM1_UP` được nối cứng với **DMA2 Stream 5, Channel 6**.
4. Cấu hình DMA2 Stream 5 ở chế độ **Memory-to-Peripheral (M→P), Circular**. Địa chỉ đích trỏ cố định tới thanh ghi đảo trạng thái nguyên tử `GPIOA->BSRR`.
5. Tạo một mảng gồm 2 phần tử `led_pattern[2]` trong SRAM chứa sẵn các mẫu bit điều khiển thanh ghi `BSRR` (kích thước 32-bit Word):
   - **Phần tử 0:** Bật LED D1 (kéo PA6 xuống 0V qua bit `BR6`) và Tắt LED D3 (kéo PA7 lên 3.3V qua bit `BS7`).
   - **Phần tử 1:** Tắt LED D1 (kéo PA6 lên 3.3V qua bit `BS6`) và Bật LED D3 (kéo PA7 xuống 0V qua bit `BR7`).
6. Cứ mỗi $0.5\text{ s}$, Timer gửi 1 yêu cầu DMA $\rightarrow$ DMA tự động chuyển 1 phần tử vào `GPIOA->BSRR` $\rightarrow$ Đổi trạng thái 2 LED. Do ở chế độ Circular, DMA tự động cuộn vòng giữa hai phần tử này mãi mãi mà CPU không cần chạy bất kỳ lệnh nào!

```
                  TIMER KÍCH HOẠT DMA GHI VÀO GPIOA->BSRR
  ┌──────────────────┐
  │   TIMER TIM1     │
  │ Chu kỳ T = 0.5s  │ ──(Sự kiện UEV / Cờ UDE)──┐
  └──────────────────┘                           │
                                                 ▼
  ┌──────────────────┐               ┌───────────────────────┐
  │  MẢNG PATTERN    │               │    DMA2 STREAM 5      │
  │    TRONG SRAM    │               │      CHANNEL 6        │
  │ [0] D1 ON, D3 OFF│ ──(Đọc M0AR)─>│ (Memory-to-Peripheral)│
  │ [1] D1 OFF, D3 ON│               │ (Chế độ Circular)     │
  └──────────────────┘               └───────────┬───────────┘
                                                 │
                                                 ▼ (Tự ghi 32-bit Word vào PAR)
                                     ┌───────────────────────┐
                                     │      GPIOA->BSRR      │
                                     └───────────┬───────────┘
                                                 │
                                                 ▼ (Phần cứng chân đổi mức)
                                     [ PA6: D1 ] và [ PA7: D3 ]
```
*Hình D.5 – Sơ đồ phối hợp giữa Timer TIM1, DMA2 và thanh ghi GPIOA->BSRR.*

**Tính toán thông số Timer TIM1:**
TIM1 nằm trên bus APB2, tần số xung nhịp Timer clock là $f_{\text{TIMCLK}} = 168\text{ MHz}$.
Chọn bộ chia tần Prescaler $PSC = 16799$, tần số đếm nhịp là:

$$f_{\text{CNT}} = \frac{168\text{ MHz}}{16799 + 1} = 10\text{ kHz}\quad (T_{\text{tick}} = 0.1\text{ ms})$$

Để tạo chu kỳ tràn $0.5\text{ s}$ ($500\text{ ms}$), số bước đếm nạp vào thanh ghi `ARR` là:

$$\text{ARR} = \frac{0.5\text{ s}}{0.1\text{ ms}} - 1 = 5000 - 1 = 4999$$

**Mã nguồn Bare-metal CMSIS hoàn chỉnh:**

```c
#include "stm32f4xx.h"

/* Mảng 2 mẫu bit ghi trực tiếp vào thanh ghi 32-bit GPIOA->BSRR:
   - Bit 0..15: Đặt chân lên mức Cao (BSy - Bit Set) -> TẮT LED (Active-Low)
   - Bit 16..31: Kéo chân xuống mức Thấp (BRy - Bit Reset) -> BẬT LED (Active-Low) */
static uint32_t led_pattern[2] = {
    (1U << (6 + 16)) | (1U << 7),  // Phần tử 0: Kéo PA6 xuống 0V (D1 SÁNG), Kéo PA7 lên 3.3V (D3 TẮT)
    (1U << 6) | (1U << (7 + 16))   // Phần tử 1: Kéo PA6 lên 3.3V (D1 TẮT), Kéo PA7 xuống 0V (D3 SÁNG)
};

void DMA_Timer_Blink_Init(void)
{
    /* 1. Cấp xung nhịp hoạt động: GPIOA, DMA2 (AHB1) và TIM1 (APB2) */
    RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN | RCC_AHB1ENR_DMA2EN;
    RCC->APB2ENR |= RCC_APB2ENR_TIM1EN;

    /* 2. Cấu hình chân PA6 và PA7 là ngõ ra Output Push-Pull, mặc định tắt LED (Mức 1) */
    GPIOA->MODER &= ~((3U << (6 * 2)) | (3U << (7 * 2)));
    GPIOA->MODER |=  ((1U << (6 * 2)) | (1U << (7 * 2)));
    GPIOA->BSRR   = (1U << 6) | (1U << 7); // Mức cao: LED tắt

    /* 3. Cấu hình Timer TIM1: 168 MHz / 16800 = 10 kHz, chu kỳ 0.5s (ARR = 4999) */
    TIM1->PSC = 16799;
    TIM1->ARR = 4999;
    TIM1->EGR = TIM_EGR_UG; // Tạo sự kiện nạp giá trị từ thanh ghi đệm
    TIM1->SR  = 0;          // Xóa cờ cập nhật ban đầu

    /* 4. Cấu hình DMA2 Stream 5, Channel 6 (Kênh TIM1_UP):
          Hướng: Memory-to-Peripheral, Chế độ: Circular, Độ rộng: 32-bit Word */
    DMA2_Stream5->CR &= ~DMA_SxCR_EN;
    while (DMA2_Stream5->CR & DMA_SxCR_EN)
    {
        /* Chờ Stream dừng hoàn toàn */
    }

    /* Xóa sạch các cờ trạng thái của Stream 5 (Nằm ở bit 6 đến 11 của HIFCR) */
    DMA2->HIFCR = (0x3DU << 6);

    DMA2_Stream5->PAR  = (uint32_t)&GPIOA->BSRR;    // Đích là thanh ghi BSRR của GPIOA
    DMA2_Stream5->M0AR = (uint32_t)led_pattern;    // Nguồn là mảng led_pattern trong SRAM
    DMA2_Stream5->NDTR = 2;                        // Mảng gồm đúng 2 phần tử

    DMA2_Stream5->CR = (6U << DMA_SxCR_CHSEL_Pos)  | // Chọn Channel 6 (TIM1_UP)
                       (1U << DMA_SxCR_DIR_Pos)    | // Hướng 01: Memory-to-Peripheral
                       DMA_SxCR_MINC               | // Tăng địa chỉ bộ nhớ (duyệt qua 2 phần tử mảng)
                       DMA_SxCR_CIRC               | // Chế độ xoay vòng Circular
                       (2U << DMA_SxCR_PSIZE_Pos)  | // Ngoại vi rộng 32-bit (BSRR là thanh ghi 32-bit)
                       (2U << DMA_SxCR_MSIZE_Pos);   // Bộ nhớ rộng 32-bit Word

    /* Sử dụng Direct Mode (không dùng FIFO) */
    DMA2_Stream5->FCR = 0;

    /* Bật Stream sẵn sàng nhận yêu cầu */
    DMA2_Stream5->CR |= DMA_SxCR_EN;

    /* 5. Cho phép phát yêu cầu DMA từ sự kiện tràn Timer (bit UDE) và khởi động Timer */
    TIM1->DIER |= TIM_DIER_UDE;
    TIM1->CR1  |= TIM_CR1_CEN;
}

int main(void)
{
    DMA_Timer_Blink_Init();

    while (1)
    {
        /* Đưa lõi CPU vào trạng thái nghỉ sâu tiết kiệm năng lượng.
           LED D1 và LED D3 vẫn luân phiên nhấp nháy hoàn toàn tự động nhờ Timer và DMA! */
        __WFI();
    }
}
```

> [!TIP] **Kiểm chứng thực tế:**
> Nạp chương trình vào kit F4VE, quan sát hai đèn LED D1 (PA6) và LED D3 (PA7) chớp tắt đảo trạng thái luân phiên nhịp nhàng mỗi $0.5\text{ s}$. 
> Nếu đặt một điểm dừng (Breakpoint) bên trong vòng lặp `while(1)`, trình gỡ lỗi sẽ dừng tại lệnh `__WFI()`. CPU hoàn toàn không hề tốn bất kỳ chu kỳ lệnh nào cho việc tính toán thời gian hay đảo bit GPIO!

---

### D.6.3 Bảng cấu hình DMA chuẩn hóa cho các ngoại vi ở các chương sau

Để chuẩn bị kiến thức nền tảng vững chắc cho các chương tiếp theo trong giáo trình, Bảng D.11 tổng hợp sẵn các tham số cấu hình DMA chuẩn hóa cho từng ngoại vi:

#### Bảng D.11 – Bảng tra cứu cấu hình DMA chuẩn hóa toàn giáo trình

| Ngoại vi & Ứng dụng cụ thể | Bộ điều khiển, Stream & Channel | Hướng truyền | Tăng địa chỉ ngoại vi (`PINC`) | Tăng địa chỉ bộ nhớ (`MINC`) | Độ rộng dữ liệu (`PSIZE / MSIZE`) | Chế độ vận hành |
|---|---|:---:|:---:|:---:|:---:|:---:|
| **ADC1 quét đa kênh liên tục (Chương 11)** | `DMA2_Stream0, Channel 0` | Ngoại vi $\rightarrow$ Bộ nhớ (P→M) | **DISABLE** (Cố định `&ADC1->DR`) | **ENABLE** (Đi dọc mảng lưu kết quả) | `Half-Word` (16-bit) | **Circular** |
| **DAC1 phát dạng sóng tuần hoàn (Chương 11)** | `DMA1_Stream5, Channel 7` | Bộ nhớ $\rightarrow$ Ngoại vi (M→P) | **DISABLE** (Cố định `&DAC->DHR12R1`) | **ENABLE** (Duyệt bảng mẫu sóng) | `Half-Word` (16-bit) | **Circular** |
| **USART1 RX nhận Ring Buffer (Chương 12)** | `DMA2_Stream2, Channel 4` | Ngoại vi $\rightarrow$ Bộ nhớ (P→M) | **DISABLE** (Cố định `&USART1->DR`) | **ENABLE** (Ghi vào mảng đệm vòng) | `Byte` (8-bit) | **Circular** |
| **USART1 TX truyền gói dữ liệu (Chương 12)** | `DMA2_Stream7, Channel 4` | Bộ nhớ $\rightarrow$ Ngoại vi (M→P) | **DISABLE** (Cố định `&USART1->DR`) | **ENABLE** (Duyệt chuỗi ký tự) | `Byte` (8-bit) | **Normal** |
| **SPI1 RX / TX truyền nhận song công (Chương 15)**| `DMA2_Stream2 (RX) / Stream 3 (TX), Ch 3` | P→M và M→P | **DISABLE** (Cố định `&SPI1->DR`) | **ENABLE** (Mảng thu / mảng phát) | `Byte` (8-bit) | **Normal** |

> [!NOTE] **Quy luật bất biến khi giao tiếp ngoại vi:**
> Trong 100% các ứng dụng giao tiếp với thanh ghi dữ liệu ngoại vi (`DR`, `BSRR`, `DHR`):
> - `PINC` luôn luôn **DISABLE** (vì thanh ghi ngoại vi chỉ có một địa chỉ vật lý cố định).
> - `MINC` luôn luôn **ENABLE** (vì vùng nhớ là một mảng gồm nhiều phần tử nằm liên tiếp nhau).

---

## D.7 Bài thực hành

> [!NOTE] **Thực hành Lab 10A:**
> Sinh viên xem tài liệu hướng dẫn chi tiết tại [Lab 10A: Kỹ thuật truyền dữ liệu DMA và Ứng dụng Timer kích hoạt DMA](../Thuc_Hanh/Lab_10A_DMA_Chep_Bo_Nho_Va_Timer_Kich_Hoat_DMA.md).
> Nội dung bài Lab bao gồm:
> 1. Thiết lập bài toán sao chép mảng dữ liệu Memory-to-Memory bằng cả Bare-metal và HAL, kiểm chứng dữ liệu và đo đạc chu kỳ lệnh bằng thanh ghi `DWT->CYCCNT`.
> 2. Lập trình cấu hình TIM1 và DMA2 Stream 5 kích hoạt chớp tắt luân phiên hai đèn LED D1 (PA6) và LED D3 (PA7) ở chế độ ngủ `__WFI()`.
> 3. Cố ý kích hoạt lỗi truy cập vùng nhớ cấm CCM RAM để khảo sát cơ chế bắt lỗi và ngắt `TEIF`.

---

## D.8 Tổng kết và Sổ tay gỡ rối phần cứng

### D.8.1 Tóm tắt kiến thức cốt lõi

1. **Bản chất DMA:** Là bộ điều khiển phần cứng có bus master độc lập, giúp chuyển dữ liệu tự động giữa Ngoại vi $\leftrightarrow$ Bộ nhớ hoặc Bộ nhớ $\leftrightarrow$ Bộ nhớ mà không tốn tải CPU.
2. **Kiến trúc STM32F407:** Gồm 2 bộ DMA1 và DMA2, mỗi bộ có 8 Stream độc lập, mỗi Stream ghép kênh 8 Channel phần cứng. DMA1 chỉ nối bus APB1; chỉ có DMA2 mới có thể truyền M2M và truy cập được thanh ghi các cổng GPIO trên bus AHB.
3. **Phân vùng bộ nhớ:** DMA truy cập tốt Flash (chỉ đọc), SRAM1, SRAM2. **Tuyệt đối không truy cập được vùng nhớ CCM RAM**.
4. **Các thanh ghi cốt lõi:** `PAR` (địa chỉ ngoại vi/nguồn), `M0AR` (địa chỉ bộ nhớ/đích), `NDTR` (số lượng phần tử dữ liệu, tối đa $65535$).
5. **Normal vs Circular:** Normal truyền 1 khối rồi dừng hẳn (`EN = 0`). Circular tự nạp lại `NDTR` và quay vòng con trỏ về đầu mảng. Kết hợp hai cờ `HTIF` và `TCIF` tạo nên kỹ thuật đệm đôi Ping-Pong hoàn hảo.
6. **Direct vs FIFO:** Direct mode phản ứng tức thời, yêu cầu `MSIZE = PSIZE`. FIFO mode cho phép gom dữ liệu, truyền theo cụm Burst và bắt buộc phải dùng cho chế độ Memory-to-Memory.

---

### D.8.2 Sổ tay xử lý sự cố (Troubleshooting Guide)

#### Bảng D.12 – Bảng chẩn đoán và khắc phục các sự cố kinh điển khi lập trình DMA

| Triệu chứng lỗi phần cứng | Nguyên nhân kỹ thuật gốc rễ | Giải pháp khắc phục triệt để |
|---|---|---|
| **DMA không chạy, giá trị NDTR không giảm** | 1. Chưa bật xung nhịp RCC cho bộ DMA (`RCC_AHB1ENR_DMAxEN`).<br>2. Chưa ghi bit `EN = 1` trong thanh ghi `DMA_SxCR`.<br>3. Chọn sai Stream hoặc Channel so với ngoại vi (sai bảng 10.4).<br>4. Ngoại vi chưa bật bit cho phép DMA (ví dụ quên bit `UDE`, `DMAR`, `DMAT`, `DMA`). | 1. Kiểm tra lại hàm cấp xung nhịp `__HAL_RCC_DMAx_CLK_ENABLE()`.<br>2. Kiểm tra cờ `EN` trước khi truyền.<br>3. Tra cứu lại Bảng D.4 chuẩn RM0090.<br>4. Bật bit DMA tương ứng trên ngoại vi. |
| **Cờ lỗi `TEIF` bật lên mức 1, Stream tự động tắt ngay lập tức** | Mảng đệm dữ liệu bị đặt nhầm vào vùng nhớ cấm **CCM RAM** (`0x1000 0000`) hoặc con trỏ trỏ vào vùng nhớ không hợp lệ. | Đảm bảo mảng đệm được cấp phát trong phân vùng **SRAM1** hoặc **SRAM2** (`0x2000 0000`). Xóa bỏ thuộc tính `.ccmram` nếu có. |
| **Dữ liệu trong mảng bị xáo trộn, sai thứ tự hoặc có byte rỗng xen kẽ** | Xung đột độ rộng dữ liệu: `PSIZE` và `MSIZE` không khớp với kiểu dữ liệu của biến (ví dụ mảng `uint16_t` nhưng cấu hình `Byte` 8-bit). | Đồng bộ độ rộng dữ liệu: Mảng `uint8_t` chọn `Byte`, mảng `uint16_t` chọn `Half-Word`, mảng `uint32_t` chọn `Word`. |
| **DMA chỉ truyền đúng 1 lần rồi dừng hẳn, không truyền tiếp** | Cấu hình nhầm ở chế độ **Normal Mode** thay vì **Circular Mode**. | Chuyển sang cấu hình `Mode = DMA_CIRCULAR`, hoặc nếu dùng Normal mode thì phải viết lệnh nạp lại `NDTR` và bật lại bit `EN = 1`. |
| **Chương trình không bao giờ nhảy vào hàm ngắt DMA** | 1. Chưa bật ngắt trong NVIC (`HAL_NVIC_EnableIRQ`).<br>2. Chưa viết hàm véc-tơ ngắt `DMAx_StreamY_IRQHandler()`.<br>3. Chưa bật bit cho phép ngắt `TCIE` trong `DMA_SxCR`. | Bật đủ 3 điều kiện: Cho phép ngắt trong `DMA_SxCR`, bật kênh NVIC, và gọi hàm `HAL_DMA_IRQHandler()` trong file `stm32f4xx_it.c`. |
| **Số lượng dữ liệu truyền bị thiếu một nửa hoặc gấp đôi** | Nhầm lẫn đơn vị của `NDTR` là số byte thay vì số phần tử. | Luôn nhớ: $\text{NDTR} = \text{Số phần tử cần truyền theo độ rộng ngoại vi PSIZE}$. |
| **Lỗi `HardFault` hoặc dữ liệu bị rác bất thường khi dùng HAL** | Con trỏ bộ đệm truyền vào hàm DMA là **biến cục bộ (nằm trên Stack)**. Khi hàm thoát ra, biến cục bộ bị giải phóng trong khi DMA vẫn đang đọc/ghi ngầm. | Luôn khai báo bộ đệm DMA là **biến toàn cục** hoặc biến có từ khóa **`static`** để vùng nhớ tồn tại vĩnh viễn trong suốt chu trình truyền. |
| **Chế độ Memory-to-Memory (M2M) không hoạt động** | 1. Sử dụng nhầm bộ điều khiển DMA1 (DMA1 không có M2M).<br>2. Chưa bật chế độ FIFO (`DMDIS = 1`).<br>3. Chọn nhầm chế độ `DMA_CIRCULAR` (M2M không hỗ trợ Circular). | Sử dụng **DMA2**, bắt buộc cấu hình `FIFOMode = DMA_FIFOMODE_ENABLE` và `Mode = DMA_NORMAL`. |
| **Ghi trạng thái GPIO bằng DMA không có tác dụng** | Sử dụng bộ điều khiển DMA1. DMA1 không kết nối với bus AHB1 nên không thể chạm tới thanh ghi GPIO. | Chuyển toàn bộ sang sử dụng bộ điều khiển **DMA2**. |

> [!NOTE]
> Bảng gỡ rối mở rộng và giải pháp chuyên sâu xem tại **Phụ lục C (mục C.10)**.

---

## D.9 Câu hỏi ôn tập và bài tập

> [!NOTE]
> Đáp án trắc nghiệm và gợi ý giải chi tiết các bài tập được cung cấp tại **Phụ lục B (mục B.D)**.

### A. Câu hỏi trắc nghiệm (Chọn một đáp án đúng nhất)

**Câu 1.** Bộ điều khiển DMA nào trên STM32F407 có khả năng thực hiện sao chép dữ liệu từ Bộ nhớ sang Bộ nhớ (Memory-to-Memory)?
A. Bộ điều khiển DMA1.  
B. Bộ điều khiển DMA2.  
C. Cả DMA1 và DMA2 đều làm được.  
D. Không bộ điều khiển nào làm được, CPU bắt buộc phải tự chép.

**Câu 2.** Mỗi bộ điều khiển DMA trên vi điều khiển STM32F407 sở hữu bao nhiêu Stream phần cứng độc lập?
A. 4 Stream.  
B. 6 Stream.  
C. 8 Stream.  
D. 16 Stream.

**Câu 3.** Vùng nhớ nào sau đây trên vi điều khiển STM32F407 mà khối phần cứng DMA **hoàn toàn không thể truy cập được**?
A. Vùng nhớ SRAM1 (`0x2000 0000`).  
B. Vùng nhớ SRAM2 (`0x2001 C000`).  
C. Vùng nhớ CCM RAM (`0x1000 0000`).  
D. Vùng nhớ Flash nội vi (`0x0800 0000`).

**Câu 4.** Một kỹ sư muốn truyền một mảng gồm $100$ phần tử kiểu `uint16_t` (Half-Word) ra ngoại vi. Giá trị cần nạp vào thanh ghi `DMA_SxNDTR` là bao nhiêu?
A. $50$  
B. $100$  
C. $200$  
D. $400$

**Câu 5.** Khi hai Stream thuộc cùng một bộ điều khiển DMA có cùng mức ưu tiên phần mềm `PL[1:0]` và cùng nhận được yêu cầu truyền đồng thời, bộ phân xử Arbiter sẽ giải quyết như thế nào?
A. Stream có chỉ số số học lớn hơn sẽ được phục vụ trước.  
B. Stream có chỉ số số học nhỏ hơn sẽ được phục vụ trước.  
C. Stream nào được kích hoạt bit `EN` trước sẽ được phục vụ trước.  
D. Bộ phân xử sẽ chọn ngẫu nhiên một trong hai Stream.

**Câu 6.** Bộ chuyển đổi `ADC1` trên STM32F407 gửi tín hiệu yêu cầu DMA tới Stream và Channel nào sau đây?
A. DMA1 Stream 0, Channel 0.  
B. DMA2 Stream 0, Channel 0.  
C. DMA2 Stream 7, Channel 4.  
D. DMA1 Stream 5, Channel 7.

**Câu 7.** Ở chế độ hoạt động xoay vòng Circular (`CIRC = 1`), khi thanh ghi đếm `NDTR` giảm về $0$, điều gì sẽ xảy ra?
A. Stream tự động dừng hẳn và bit `EN` bị kéo về 0.  
B. Phần cứng tự động nạp lại giá trị ban đầu cho `NDTR`, bật cờ `TCIF` và tiếp tục truyền dữ liệu.  
C. Xảy ra lỗi truyền `TEIF` và hệ thống báo ngắt lỗi bus.  
D. CPU bắt buộc phải ghi lại địa chỉ thanh ghi `PAR` thì DMA mới chạy tiếp.

**Câu 8.** Cờ trạng thái `HTIF` (Half Transfer Interrupt Flag) trong DMA được thiết kế nhằm mục đích kỹ thuật gì?
A. Báo hiệu phát sinh lỗi phần cứng đường truyền bus.  
B. Báo hiệu đã truyền xong đúng một nửa khối dữ liệu, cho phép CPU xử lý nửa dữ liệu đó theo kỹ thuật Ping-Pong Buffer.  
C. Báo hiệu bộ đệm hàng đợi FIFO đã đầy hoàn toàn.  
D. Báo hiệu luồng truyền Stream đã bị phần mềm tắt khẩn cấp.

---

### B. Câu hỏi lý thuyết

**Câu 9.** Trình bày chi tiết lý do vì sao kỹ thuật truyền dữ liệu bằng DMA lại giảm tải đáng kể cho lõi CPU so với phương pháp sử dụng ngắt thông thường khi thu nhận luồng dữ liệu UART liên tục ở tốc độ cao.  
**Câu 10.** Phân biệt sự khác nhau giữa chế độ trực tiếp (Direct Mode) và chế độ bộ đệm (FIFO Mode) trong một Stream DMA. Trong trường hợp ứng dụng nào thì lập trình viên bắt buộc phải kích hoạt chế độ FIFO Mode?  
**Câu 11.** So sánh nguyên lý vận hành của chế độ Normal Mode và Circular Mode. Hãy nêu ít nhất hai bài toán ứng dụng thực tế phù hợp nhất cho mỗi chế độ.  
**Câu 12.** Giải thích vì sao bộ điều khiển DMA không thể truy cập vào vùng nhớ CCM RAM trên STM32F407. Hiện tượng gì sẽ xảy ra đối với thanh ghi cờ trạng thái và hoạt động của Stream nếu người lập trình cố tình đặt mảng đệm DMA vào vùng nhớ này?  
**Câu 13.** Trình bày bản chất kỹ thuật đệm đôi Ping-Pong (Double Buffering) dựa trên sự kết hợp của hai cờ ngắt `HTIF` và `TCIF` trong chế độ Circular Mode. Phân tích cách kỹ thuật này ngăn ngừa hiện tượng xung đột dữ liệu (Race Condition).  
**Câu 14.** Phân tích kiến trúc Bus Matrix để giải thích vì sao khi cần điều khiển ghi/đọc trạng thái các chân GPIO bằng DMA thì bắt buộc phải sử dụng bộ điều khiển DMA2 mà không thể dùng DMA1.  
**Câu 15.** Trình bày các bước tra cứu và xác định Stream và Channel thích hợp trong bảng DMA Request Mapping của tài liệu RM0090 khi muốn cấu hình DMA nhận dữ liệu cho ngoại vi `USART1_RX`.  
**Câu 16.** Giải thích nguyên nhân vì sao tuyệt đối không được truyền con trỏ trỏ tới một biến cục bộ (Local Variable nằm trên Stack) vào các hàm khởi động truyền DMA như `HAL_UART_Transmit_DMA()`. Hậu quả thực tế xảy ra trong bộ nhớ là gì?

---

### C. Bài tập tính toán

**Bài 1.** Một cổng truyền thông nối tiếp USART hoạt động ở tốc độ $921600\text{ bps}$, khung truyền chuẩn 8N1 ($10\text{ bit/byte}$).
a) Hãy tính toán số lượng ngắt mà CPU phải phục vụ trong mỗi giây nếu sử dụng ngắt thu từng byte `RXNE`.
b) Nếu hệ thống chuyển sang sử dụng DMA Circular với bộ đệm dung lượng $256\text{ byte}$ và chỉ xử lý dữ liệu khi có ngắt hoàn tất khối `TCIF`, số lượng ngắt mà CPU phải phục vụ trong mỗi giây giảm xuống còn bao nhiêu? Hãy tính tỷ lệ giảm tải ngắt cho CPU.

**Bài 2.** Một kỹ sư cần truyền một khối dữ liệu có dung lượng chính xác là $2\text{ KB}$ ($2048\text{ byte}$). Hãy tính toán giá trị số nguyên cần nạp vào thanh ghi `DMA_SxNDTR` trong ba trường hợp độ rộng dữ liệu ngoại vi `PSIZE` lần lượt là:
a) `PSIZE = 00b` (Byte - 8 bit).
b) `PSIZE = 01b` (Half-Word - 16 bit).
c) `PSIZE = 10b` (Word - 32 bit).

**Bài 3.** Một hệ thống thu thập dữ liệu sử dụng bộ chuyển đổi ADC lấy mẫu đều đặn với tốc độ $100{,}000\text{ mẫu/giây}$ (100 kSPS), mỗi mẫu có độ phân giải 12-bit được lưu trong một phần tử 16-bit (`Half-Word`). Dữ liệu được đẩy liên tục vào một bộ đệm Circular dung lượng $256$ phần tử.
a) Tính tần số phát sinh của ngắt nửa khối `HTIF` và ngắt xong khối `TCIF`.
b) CPU có một khoảng thời gian tối đa là bao nhiêu miligiây để xử lý xong mỗi nửa bộ đệm trước khi nửa đó bị phần cứng DMA ghi đè dữ liệu mới?

**Bài 4.** Trong Ứng dụng 10.6.2, giả sử muốn thay đổi tốc độ chớp tắt của hai đèn LED D1 và LED D3 thành chu kỳ $250\text{ ms}$ đổi trạng thái một lần (thay vì $0.5\text{ s}$). Biết xung nhịp cấp cho Timer TIM1 là $f_{\text{TIMCLK}} = 168\text{ MHz}$. Nếu giữ nguyên hệ số Prescaler $PSC = 16799$, hãy tính giá trị số nguyên cần nạp vào thanh ghi `TIM1->ARR`.

**Bài 5.** Một bộ định thời `TIM2` (hoạt động trên bus APB1 với xung nhịp Timer clock $84\text{ MHz}$) được sử dụng để kích hoạt DMA xuất dữ liệu tuần hoàn ra bộ chuyển đổi DAC nhằm phát một tín hiệu sóng hình Sin có tần số đúng $1\text{ kHz}$. Bảng mẫu sóng sin được số hóa gồm $48$ điểm mẫu. Hãy tính tần số kích hoạt yêu cầu của Timer và giá trị cần nạp vào thanh ghi `TIM2->ARR` khi chọn bộ chia tần số `PSC = 0`.

---

### D. Bài tập lập trình thực hành

**Bài L1 (Đo đạc và đánh giá hiệu năng chuyển dữ liệu):**
Mở rộng Ứng dụng 10.6.1, tiến hành đo đạc số chu kỳ CPU (`cycles_cpu` và `cycles_start`) với ba kích thước khối dữ liệu khác nhau: $64$ từ, $1024$ từ và $4096$ từ ($16\text{ KB}$). Lập bảng thống kê so sánh, vẽ đồ thị tương quan và rút ra kết luận: Ở kích thước khối dữ liệu tối thiểu là bao nhiêu thì việc sử dụng DMA bắt đầu mang lại lợi thế vượt trội so với hàm phần mềm `memcpy()`?

**Bài L2 (Điều khiển tần số chớp tắt LED bằng nút bấm phần cứng):**
Mở rộng Ứng dụng 10.6.2, sử dụng nút nhấn K1 (chân `PE3`, tích cực mức Thấp) để chuyển đổi luân phiên tốc độ nhấp nháy của hai đèn LED D1 và D3 giữa hai mức: $0.5\text{ s}$ và $0.25\text{ s}$ bằng cách ghi giá trị mới vào thanh ghi `TIM1->ARR`. Sử dụng nút nhấn WK_UP (chân `PA0`, tích cực mức Cao) để thiết lập lại tốc độ về $0.5\text{ s}$. Yêu cầu viết thuật toán chống dội phím (Debouncing) tin cậy và không sử dụng trễ chặn `HAL_Delay()`.

**Bài L3 (Điền mảng nhanh giống hàm `memset()` bằng DMA):**
Sử dụng bộ điều khiển `DMA2` ở chế độ Memory-to-Memory để điền nhanh một giá trị hằng số cố định `0x5A5A5A5A` vào toàn bộ một mảng gồm $512$ phần tử 32-bit (tương tự như hàm `memset()`). 
*Gợi ý kỹ thuật:* Vô hiệu hóa chế độ tăng địa chỉ nguồn (`PINC = 0`) trong khi vẫn cho phép tăng địa chỉ đích (`MINC = 1`). Viết chương trình kiểm tra toàn bộ mảng đích và bật sáng LED D1 nếu kết quả điền mảng chính xác.

**Bài L4 (Bắt lỗi truy cập bộ nhớ cấm và kích hoạt cờ `TEIF`):**
Viết chương trình cố tình cấu hình một luồng truyền Memory-to-Memory trên `DMA2_Stream0` với con trỏ nguồn trỏ vào một mảng được định vị bên trong phân vùng CCM RAM (sử dụng thuộc tính `__attribute__((section(".ccmram")))`). Kích hoạt ngắt lỗi truyền dữ liệu `TEIE` và triển khai hàm xử lý ngắt để phát hiện cờ `TEIF`. Trong hàm Callback báo lỗi `XferErrorCallback`, bật sáng đèn LED D3 (PA7) để chỉ thị hệ thống đã bắt lỗi phần cứng thành công.

---

## D.10 Tài liệu tham khảo

1. **STMicroelectronics**, *RM0090 Reference Manual: STM32F405/415, STM32F407/417, STM32F427/437 and STM32F429/439 advanced Arm-based 32-bit MCUs*, Chương 10: Direct Memory Access Controller (DMA).
2. **STMicroelectronics**, *Datasheet STM32F405xx, STM32F407xx (DS8626)*: Memory Mapping, Multi-AHB Bus Matrix architecture, SRAM1, SRAM2, and Core Coupled Memory (CCM).
3. **STMicroelectronics**, *Application Note AN4031: Using the DMA controller on STM32F2, STM32F4 and STM32F7 Series microcontrollers*.
4. **STMicroelectronics**, *User Manual UM1725: Description of STM32F4 HAL and Low-layer drivers*, Mục: DMA Firmware driver.
5. **Tài liệu phần cứng Kit STM32 F4VE V2.0 (STM32F407VET6 Core Board)**: Sơ đồ nguyên lý các ngoại vi Onboard LED D1 (`PA6`), LED D3 (`PA7`), nút nhấn WK_UP (`PA0`), nút nhấn K1 (`PE3`).

---

> **ĐIỀU HƯỚNG GIÁO TRÌNH STM32F407**
> [← Chương 10: ADC & DAC (tích hợp DMA)](Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🏠 Mục lục Giáo trình](README.md) | [Chương 11: UART/USART (tích hợp DMA) →](Chuong_11_Truyen_Thong_Noi_Tiep_UART_Va_USART.md)

Thẻ liên kết chủ đề: #stm32f4 #arm_cortex_m4 #giao_trinh #phu_luc_d #dma #stream #channel #circular #memory_to_memory #fifo
