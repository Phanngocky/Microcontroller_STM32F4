> **HỆ THỐNG THỰC HÀNH TẠI LỚP STM32F407**
> [📋 Danh mục thực hành tại lớp](README.md) | [📖 Lý thuyết Chương 11](../Ly_Thuyet/Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🧪 Thí nghiệm Lab 11A](Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md)

---

# Bài Thực Hành Tại Lớp TH 11: Bộ Chuyển Đổi Tương Tự - Số ADC (Bài Thực Hành Mẫu)

Tài liệu mẫu cho giáo viên và sinh viên. Bài ADC dùng làm khuôn để thống nhất cách tổ chức các bài thực hành khác. Kit STM32 F4VE V2.0 (STM32F407VET6), thư viện HAL, STM32CubeIDE.

## 0. Khuôn chuẩn của một bài thực hành

Mọi bài thực hành theo cùng một khuôn. Các mục 1 đến 7 viết một lần cho cả bài lớn. Trong từng bài nhỏ (A, B, C...) lặp lại các mục riêng: kết cấu, cấu hình CubeMX bổ sung, các bước, kết quả, câu hỏi, lỗi, bài tập.

| Mục | Nội dung | Mục đích |
| --- | --- | --- |
| 1. Mục tiêu và đầu ra | Việc sinh viên làm được, sản phẩm nộp | Giáo viên biết kiểm tra cái gì |
| 2. Chuẩn bị | Kiến thức cần có, thiết bị, thời lượng | Không phát sinh thiếu sót giữa giờ |
| 3. Kiến thức nền | Nguyên lý, công thức, thanh ghi liên quan | Hiểu trước khi làm |
| 4. Kết cấu hệ thống | Sơ đồ khối, luồng dữ liệu, module và file | Thấy bài nằm ở đâu trong project |
| 5. Phân bổ chân và tài nguyên | Bảng chân, timer, DMA, ngắt đã dùng | Tránh xung đột giữa các bài |
| 6. Mạch ngoài | Sơ đồ nối, tính toán, an toàn | Không hỏng kit |
| 7. Cấu hình CubeMX | Từng bước, mỗi tham số có giải thích | Hiểu vì sao chọn giá trị |
| 8. Các bước thực hành | Mỗi bước có: việc làm, giải thích, mã, kiểm tra | Làm theo được và hiểu |
| 9. Kết quả mong đợi | Số liệu, hiện tượng, cách đo kiểm tra | Tự đánh giá được |
| 10. Câu hỏi và đáp án gợi ý | 3 đến 5 câu | Kiểm tra hiểu bản chất |
| 11. Lỗi thường gặp | Hiện tượng, nguyên nhân, cách xử lý | Giảm thời gian gỡ lỗi |
| 12. Bài tập mở rộng | 2 đến 3 bài, tăng dần độ khó | Phân loại sinh viên |
| 13. Đóng gói module | Giao diện `.h`, dùng cho project | Nối các bài với nhau |

## 1. Mục tiêu và đầu ra

Sau bài 11, sinh viên:

- Giải thích được cách ADC1 biến điện áp thành số và tính được thời gian chuyển đổi.
- Cấu hình ADC1 bằng CubeMX và bằng thanh ghi (CMSIS).
- Đọc ADC theo ba cách: Polling, Interrupt, DMA.
- Đọc nhiều kênh bằng phần mềm (không Scan) và bằng chuỗi Rank (Scan Mode).
- Đối chiếu số đo với đồng hồ vạn năng, sai lệch dưới 3 phần trăm.

Sản phẩm nộp mỗi bài nhỏ: project chạy được, bảng số liệu (giá trị ADC, mV tính được, mV đo bằng đồng hồ), trả lời câu hỏi.

| Bài nhỏ | Nội dung | Thời lượng |
| --- | --- | --- |
| 11A | Một kênh, Polling (HAL hướng dẫn, CMSIS thực hành) | 135 phút |
| 11B | Một kênh, Interrupt | 90 phút |
| 11C | Nhiều kênh, không Scan Mode | 90 phút |
| 11D | Nhiều kênh, Scan Mode + Interrupt | 90 phút |
| 11E | Nhiều kênh, Scan Mode + DMA | 135 phút |

## 2. Chuẩn bị

**Kiến thức cần có:** GPIO (Bài 04), SysTick và `sched` (Bài 05), ngắt NVIC (Bài 06), Timer (Bài 07), DMA (Bài 10).

**Thiết bị:** kit F4VE và ST-Link, mạch USB-TTL (chỉ nối TX, RX, GND, không nối VCC), breadboard, dây nối, điện trở 10 kΩ (hai cái), 22 kΩ (một cái), tụ 100 nF (hai cái, tùy chọn), đồng hồ vạn năng.

**File `retarget.c` do giáo viên cấp sẵn.** Phần 2 học ADC trước UART (Bài 12), nên `printf` được nối sẵn ra USART1. Sinh viên chưa cần hiểu bên trong. Nội dung file:

```c
#include <stdio.h>
#include "main.h"

extern UART_HandleTypeDef huart1;

/* newlib (STM32CubeIDE) gọi hàm này cho mỗi ký tự của printf */
int __io_putchar(int ch)
{
  HAL_UART_Transmit(&huart1, (uint8_t *)&ch, 1, 10);
  return ch;
}
```

Các bài in số nguyên (mV) để không phải bật hỗ trợ in số thực của `printf`.

## 3. Kiến thức nền

### 3.1. ADC làm gì

ADC1 chuyển điện áp đầu vào 0 đến 3,3 V (Vref+) thành số nguyên 0 đến 4095 (12 bit). Mỗi bước là 3,3 V / 4096 ≈ 0,8 mV. Điện áp tính ngược lại từ giá trị đọc:

`mV = raw × 3300 / 4095`

### 3.2. Một lần chuyển đổi gồm hai giai đoạn

1. **Lấy mẫu (sampling):** tụ trong ADC nạp đến điện áp chân. Thời gian lấy mẫu chọn được: 3, 15, 28, 56, 84, 112, 144 hoặc 480 chu kỳ clock ADC.
2. **Chuyển đổi (SAR):** so sánh lần lượt từng bit, 12 chu kỳ cho độ phân giải 12 bit.

Thời gian một lần chuyển đổi: `T = (chu kỳ lấy mẫu + 12) / f_ADC`.

Ví dụ với 84 chu kỳ và f\_ADC = 21 MHz: `T = 96 / 21 MHz ≈ 4,57 µs`. Nguồn tín hiệu có trở kháng càng lớn thì cần lấy mẫu càng lâu.

### 3.3. Các chế độ chuyển đổi

| Chế độ | Ý nghĩa | Tham số CubeMX |
| --- | --- | --- |
| Single | Chuyển đổi một lần rồi dừng | Continuous Conversion Mode = Disabled |
| Continuous | Xong lần này tự bắt đầu lần sau | Continuous Conversion Mode = Enabled |
| Scan | Chuyển đổi lần lượt các Rank trong chuỗi | Scan Conversion Mode = Enabled |
| Kích phần mềm | CPU ra lệnh bắt đầu | External Trigger = Software Start |
| Kích ngoài | Timer hoặc EXTI ra lệnh bắt đầu (bài 11F) | External Trigger = Timer... |

### 3.4. Thanh ghi và cờ cần biết

| Thanh ghi | Vai trò |
| --- | --- |
| `ADC1->CR1` | Độ phân giải (RES), bật Scan (SCAN), bật ngắt EOC (EOCIE) |
| `ADC1->CR2` | Bật ADC (ADON), liên tục (CONT), bắt đầu (SWSTART), DMA, chọn cờ EOC (EOCS) |
| `ADC1->SQR1..SQR3` | Chuỗi Rank: độ dài chuỗi (L) và kênh ở từng Rank |
| `ADC1->SMPR1, SMPR2` | Thời gian lấy mẫu từng kênh |
| `ADC1->SR` | Cờ EOC (xong), OVR (mất dữ liệu do chưa đọc kịp) |
| `ADC1->DR` | Kết quả chuyển đổi. Đọc `DR` sẽ xóa cờ EOC |

ADC1 chỉ có một thanh ghi `DR` cho tất cả các kênh. Sau mỗi kênh, kết quả mới ghi đè kết quả cũ. Đây là lý do cần ngắt hoặc DMA khi đọc nhiều kênh theo chuỗi.

### 3.5. Vì sao chân phải ở chế độ Analog

Chế độ Analog ngắt bộ đệm số và điện trở kéo của chân. Nhờ đó điện áp đến ADC không bị ảnh hưởng và chân không tốn dòng khi điện áp ở mức giữa. CubeMX tự đặt Analog khi chọn chân làm kênh ADC. Khi viết bằng thanh ghi, phải đặt `MODER` = 11.

## 4. Kết cấu hệ thống

### 4.1. Sơ đồ khối

```
Cầu phân áp 1 --PA1--+
                       +--> ADC1 (chọn kênh -> SAR 12 bit) --> DR
Cầu phân áp 2 --PA2--+                                       |
                                    11A, 11C: CPU đọc (chờ EOC)
                                    11B, 11D: ngắt EOC -> callback
                                    11E     : DMA -> adc_buf[] trong RAM
                                                       |
                                      chương trình: quy đổi mV -> printf -> USART1 (PA9) -> máy tính
```

### 4.2. Ba lớp phần mềm

| Lớp | Nội dung | File |
| --- | --- | --- |
| Ứng dụng | Quy đổi mV, in kết quả, chạy định kỳ 500 ms | `main.c` |
| Dịch vụ | Gói `adc_dma` (bài 11E), `sched` (Bài 05) | `adc_dma.c`, `adc_dma.h` |
| Driver HAL | `hadc1`, `hdma_adc1`, `huart1` do CubeMX sinh | `adc.c`, `dma.c`, `usart.c` |

### 4.3. Luồng dữ liệu từng bài nhỏ

| Bài | Ai kích chuyển đổi | Ai lấy kết quả | Nơi lưu |
| --- | --- | --- | --- |
| 11A | CPU (`HAL_ADC_Start`) | CPU, chờ EOC | `adc_raw` |
| 11B | CPU (`HAL_ADC_Start_IT`) | Callback trong ngắt | `adc_raw`, cờ `adc_ready` |
| 11C | CPU, mỗi kênh một lần | CPU, chờ EOC | `ch1`, `ch2` |
| 11D | CPU, một lần cho cả chuỗi | Callback gọi hai lần mỗi chuỗi | `adc_val[rank]` |
| 11E | ADC tự chạy liên tục | DMA | `adc_buf[]` |

## 5. Phân bổ chân và tài nguyên

### 5.1. Chân sử dụng

| Chức năng | Chân | Cấu hình | Ghi chú |
| --- | --- | --- | --- |
| ADC1\_IN1 | PA1 | Analog | Cầu phân áp 1, khoảng 1,65 V |
| ADC1\_IN2 | PA2 | Analog | Cầu phân áp 2, khoảng 2,27 V |
| USART1\_TX | PA9 | AF7 | Cổng Serial, nối RX của USB-TTL |
| USART1\_RX | PA10 | AF7 | Cổng Serial, nối TX của USB-TTL |
| LED D1 | PA6 | Output, mức thấp là sáng | Báo hoạt động (11B) |
| SWD | PA13, PA14 | Giữ nguyên | Không đổi để còn nạp được |

### 5.2. Chân không dùng cho ADC trong bài này

| Chân | Lý do |
| --- | --- |
| PA0 (IN0) | Nút WK\_UP trên kit, điện áp bị nút kéo |
| PA4, PA5 (IN4, IN5) | Dành cho DAC (bài 11H) |
| PA6, PA7 (IN6, IN7) | LED D1, D3 |
| PB0 (IN8), PB1 (IN9) | Flash W25Q16 và đèn nền LCD |
| PC5 (IN15) | Tín hiệu PEN của cảm ứng |

Chân còn dùng được cho ADC: PA1, PA2, PA3, PC0, PC1, PC2, PC3, PC4.

### 5.3. Bảng ánh xạ kênh ADC1 sang chân (STM32F407)

| Kênh | Chân | Kênh | Chân |
| --- | --- | --- | --- |
| IN0 | PA0 | IN9 | PB1 |
| IN1 | PA1 | IN10 | PC0 |
| IN2 | PA2 | IN11 | PC1 |
| IN3 | PA3 | IN12 | PC2 |
| IN4 | PA4 | IN13 | PC3 |
| IN5 | PA5 | IN14 | PC4 |
| IN6 | PA6 | IN15 | PC5 |
| IN7 | PA7 | IN16 | Cảm biến nhiệt độ chip |
| IN8 | PB0 | IN17 | Vrefint |

### 5.4. Tài nguyên ngoài chân

| Tài nguyên | Dùng ở | Ghi chú |
| --- | --- | --- |
| ADC1 | 11A đến 11E | Các bài không chạy đồng thời |
| Ngắt `ADC_IRQn` | 11B, 11D | Bật trong NVIC |
| DMA2 Stream 0, Channel 0 | 11E | Đúng theo bảng DMA của F407 cho ADC1 |
| USART1 | Tất cả | In kết quả, 115200 8N1 |
| SysTick | Tất cả | `HAL_Delay`, `HAL_GetTick` |

## 6. Mạch ngoài

### 6.1. Cầu phân áp

Kit chưa có biến trở, nên dùng cầu phân áp để tạo điện áp biết trước. Điện áp tại nút giữa: `V = 3,3 × R2 / (R1 + R2)`.

| Cầu | R1 (phía 3V3) | R2 (phía GND) | Điện áp tính | Giá trị ADC dự kiến |
| --- | --- | --- | --- | --- |
| 1, nối PA1 | 10 kΩ | 10 kΩ | 1,65 V | khoảng 2048 |
| 2, nối PA2 | 10 kΩ | 22 kΩ | 2,27 V | khoảng 2815 |

Hai tỉ lệ khác nhau để sinh viên phân biệt được hai kênh. Có thể thêm tụ 100 nF giữa nút giữa và GND để giảm nhiễu.

### 6.2. An toàn

- Điện áp vào chân ADC không được vượt 3,3 V và không âm. Không nối 5 V.
- Kiểm tra bằng đồng hồ trước khi cắm dây vào chân.
- Nối GND chung giữa kit, USB-TTL và mạch phân áp.
- Đo thêm điện áp 3V3 thực tế của kit. Nếu lệch nhiều so với 3,300 V thì dùng giá trị đo thay cho 3300 trong công thức.

## 7. Cấu hình CubeMX chung

Các bước này dùng cho cả năm bài nhỏ. Phần khác nhau của từng bài ghi ở mục cấu hình bổ sung của bài đó.

### Bước 1. Tạo project

File, New, STM32 Project, chọn `STM32F407VETx`. Đặt tên project theo mẫu `Lab11A_ADC_Polling`.

### Bước 2. SYS và RCC

| Mục | Giá trị | Giải thích |
| --- | --- | --- |
| Pinout, SYS, Debug | Serial Wire | Giữ chân PA13, PA14 để nạp và gỡ lỗi |
| SYS, Timebase Source | SysTick | `HAL_Delay` và `HAL_GetTick` dùng SysTick |
| RCC, High Speed Clock (HSE) | Crystal/Ceramic Resonator | Kit dùng thạch anh ngoài |

### Bước 3. Cây clock

Trong tab Clock Configuration: chọn nguồn PLL là HSE, đặt HCLK = 168 MHz rồi để CubeMX tự tính. Kết quả cần đạt: APB1 = 42 MHz, APB2 = 84 MHz.

Giải thích: ADC nằm trên APB2, nên clock ADC tính từ 84 MHz. Nếu kit dùng thạch anh khác 8 MHz, phải chỉnh lại giá trị HSE trong CubeMX.

### Bước 4. USART1

| Mục | Giá trị | Giải thích |
| --- | --- | --- |
| Mode | Asynchronous | Truyền không đồng bộ |
| Baud Rate | 115200 | Khớp với phần mềm terminal |
| Word Length, Parity, Stop Bits | 8 Bits, None, 1 | Khung 8N1 phổ biến nhất |
| Chân | PA9 (TX), PA10 (RX) | CubeMX tự gán |

### Bước 5. LED D1

PA6 đặt GPIO\_Output, User Label `LED_D1`, GPIO output level = High. Giải thích: LED nối kiểu sink (mức thấp là sáng), nên mức ban đầu High để LED tắt.

### Bước 6. ADC1 (các tham số chung)

Trong Analog, ADC1: chọn kênh theo từng bài (IN1, IN2). Phần ADC\_Settings:

| Tham số | Giá trị chung | Giải thích |
| --- | --- | --- |
| Clock Prescaler | PCLK2 divided by 4 | 84 MHz / 4 = 21 MHz, nhỏ hơn giới hạn 36 MHz |
| Resolution | 12 bits | Chuyển đổi 12 chu kỳ, kết quả 0 đến 4095 |
| Data Alignment | Right alignment | Giá trị nằm ở 12 bit thấp của `DR`, đọc trực tiếp được |
| Sampling Time (mỗi Rank) | 84 Cycles | Thời gian lấy mẫu đủ cho nguồn vài chục kΩ |
| External Trigger Conversion Source | Regular Conversion launched by software | CPU ra lệnh bắt đầu |

Các tham số Scan, Continuous, DMA Continuous Requests, End Of Conversion Selection, Number Of Conversion khác nhau theo từng bài, xem mục cấu hình bổ sung.

### Bước 7. Sinh mã

Project Manager, Toolchain STM32CubeIDE. Code Generator: giữ ô "Generate peripheral initialization as a pair of .c/.h files". Nhấn GENERATE CODE. Thêm file `retarget.c` vào `Core/Src`.

Quy tắc viết mã: chỉ viết giữa các cặp `USER CODE BEGIN` và `USER CODE END` để CubeMX không xóa khi sinh lại mã.

## Bài 11A. ADC một kênh, Polling

HAL để giáo viên làm mẫu, CMSIS để sinh viên thực hành.

### 11A.1. Mục tiêu và đầu ra

- Thực hiện đúng quy trình đọc ADC: bật ADC, ra lệnh, chờ cờ EOC, đọc `DR`.
- Dùng bốn hàm HAL: `HAL_ADC_Start`, `HAL_ADC_PollForConversion`, `HAL_ADC_GetValue`, `HAL_ADC_Stop`.
- Viết lại cùng chức năng bằng thanh ghi CMSIS để thấy HAL làm những việc gì bên trong.
- Đầu ra: bảng ba điểm đo (cầu phân áp, GND, 3V3) gồm giá trị ADC, mV tính được, mV đo bằng đồng hồ.

Phân công: Phần A (HAL) giáo viên làm mẫu, khoảng 40 phút. Phần B (CMSIS) sinh viên tự làm, khoảng 60 phút.

### 11A.4. Kết cấu riêng

```
while (1):
  HAL_ADC_Start  -> ADC chuyển đổi 4,57 µs
  PollForConversion (CPU đứng chờ cờ EOC)
  GetValue (đọc DR)  -> raw -> mV -> printf
  HAL_ADC_Stop
  HAL_Delay(500)
```

CPU chỉ làm một việc tại một thời điểm. Trong lúc chờ EOC và trong `HAL_Delay`, CPU không làm việc gì khác.

### 11A.7. Cấu hình CubeMX bổ sung

Trong ADC1, bật IN1. Đặt các tham số sau (ngoài tham số chung ở mục 7):

| Tham số | Giá trị | Giải thích |
| --- | --- | --- |
| Scan Conversion Mode | Disabled | Chỉ có một kênh |
| Continuous Conversion Mode | Disabled | Mỗi lần chỉ chuyển đổi khi CPU ra lệnh |
| Discontinuous Conversion Mode | Disabled | Không chia chuỗi thành nhóm nhỏ |
| DMA Continuous Requests | Disabled | Chưa dùng DMA |
| End Of Conversion Selection | EOC flag at the end of single conversion | Cờ EOC lên sau mỗi kênh |
| Number Of Conversion | 1 | Chuỗi có một phần tử |
| Rank 1 | Channel 1, Sampling Time 84 Cycles | Kênh PA1 |

NVIC: không bật ngắt ADC ở bài này.

### 11A.8. Các bước thực hành

#### Phần A. Dùng HAL

**Bước 1. Tạo project và cấu hình.**

- Việc làm: làm các bước 1 đến 7 ở mục 7, thêm bảng 11A.7. Tên project `Lab11A_ADC_Polling`.
- Giải thích: cấu hình chung (clock, USART1, LED) dùng cho mọi bài nhỏ, nên làm một lần và nhân bản cho các bài sau.
- Kiểm tra: ở tab Pinout, PA1 hiện nhãn `ADC1_IN1`, PA9 và PA10 hiện `USART1_TX` và `USART1_RX`.

**Bước 2. Lắp mạch.**

- Việc làm: lắp cầu phân áp 1 (10 kΩ trên, 10 kΩ dưới) nối nút giữa vào PA1. Nối GND chung. Nối RX của USB-TTL vào PA9, TX của USB-TTL vào PA10.
- Giải thích: TX của kit nối sang RX của máy tính và ngược lại. GND chung để các mức điện áp có cùng mốc.
- Kiểm tra: dùng đồng hồ đo nút giữa, kết quả khoảng 1,65 V trước khi cắm vào PA1.

**Bước 3. Viết mã đọc ADC.**

- Việc làm: thêm `#include <stdio.h>` ở `USER CODE BEGIN Includes`. Thêm biến ở `USER CODE BEGIN PV`. Viết vòng lặp ở `USER CODE BEGIN 3`.
- Giải thích: từng dòng được ghi chú trong mã. Hàm `HAL_ADC_Start` bật ADC (nếu chưa bật) và ra lệnh chuyển đổi bằng cờ SWSTART.

```c
/* USER CODE BEGIN PV */
uint16_t adc_raw = 0;
uint32_t adc_mv  = 0;
/* USER CODE END PV */

/* trong while (1), giữa USER CODE BEGIN 3 và USER CODE END 3 */
HAL_ADC_Start(&hadc1);                                  /* 1. ra lệnh chuyển đổi */
if (HAL_ADC_PollForConversion(&hadc1, 10) == HAL_OK)    /* 2. chờ EOC, tối đa 10 ms */
{
  adc_raw = HAL_ADC_GetValue(&hadc1);                   /* 3. đọc DR, xóa EOC */
  adc_mv  = (uint32_t)adc_raw * 3300 / 4095;            /* 4. đổi ra mV */
  printf("ADC = %4u, V = %lu mV\r\n", adc_raw, adc_mv);
}
HAL_ADC_Stop(&hadc1);                                   /* 5. tắt ADC */
HAL_Delay(500);
```

- Kiểm tra: dịch không lỗi, không cảnh báo về `printf`.

**Bước 4. Nạp và quan sát.**

- Việc làm: nạp chương trình, mở terminal (115200, 8N1) trên máy tính.
- Giải thích: mỗi 500 ms terminal in một dòng gồm giá trị ADC và mV.
- Kiểm tra: giá trị khoảng 2048 và 1650 mV.

**Bước 5. Thử các điểm biên.**

- Việc làm: nối PA1 vào GND, rồi vào 3V3, rồi nối lại cầu phân áp. Ghi bảng kết quả.
- Giải thích: hai điểm biên cho biết dải đo thật của ADC (khoảng 0 và 4095).
- Kiểm tra: xem mục 11A.9.

#### Phần B. Viết lại bằng CMSIS

**Bước 6. Tạo project không có ADC.**

- Việc làm: nhân bản project, đặt tên `Lab11A_ADC_CMSIS`. Trong CubeMX tắt ADC1 (bỏ chọn IN1), giữ USART1, LED, clock. Sinh lại mã.
- Giải thích: CubeMX không sinh mã ADC, nên toàn bộ phần ADC do sinh viên tự viết. Phần HAL của clock và UART vẫn dùng bình thường.
- Kiểm tra: không còn file `adc.c` trong project.

**Bước 7. Viết hàm khởi tạo ADC bằng thanh ghi.**

- Việc làm: thêm hàm sau ở `USER CODE BEGIN 4`.
- Giải thích: mỗi dòng ứng với một mục trong bảng cấu hình CubeMX ở 11A.7.

```c
static void ADC1_Init(void)
{
  RCC->AHB1ENR |= RCC_AHB1ENR_GPIOAEN;      /* clock GPIOA */
  RCC->APB2ENR |= RCC_APB2ENR_ADC1EN;       /* clock ADC1 */

  GPIOA->MODER |= (3U << (1 * 2));          /* PA1 = Analog (MODER = 11) */

  ADC->CCR = (ADC->CCR & ~ADC_CCR_ADCPRE)
           | ADC_CCR_ADCPRE_0;              /* ADCPRE = 01: PCLK2 / 4 */

  ADC1->CR1 = 0;                            /* 12 bit, không Scan */
  ADC1->CR2 = 0;                            /* không Continuous, kích phần mềm, căn phải */

  ADC1->SQR1 = 0;                           /* L = 0: chuỗi 1 phần tử */
  ADC1->SQR3 = 1;                           /* Rank 1 = kênh 1 */

  ADC1->SMPR2 = (4U << (1 * 3));            /* kênh 1: SMP = 100 = 84 chu kỳ */

  ADC1->CR2 |= ADC_CR2_ADON;                /* bật ADC */
  HAL_Delay(1);                             /* chờ ADC ổn định (khoảng 3 µs) */
}
```

- Kiểm tra: dịch không lỗi.

**Bước 8. Viết hàm đọc và gọi trong vòng lặp.**

```c
static uint16_t ADC1_Read(void)
{
  ADC1->CR2 |= ADC_CR2_SWSTART;                 /* ra lệnh chuyển đổi */
  while (!(ADC1->SR & ADC_SR_EOC)) { }          /* chờ cờ EOC */
  return (uint16_t)ADC1->DR;                    /* đọc DR, xóa EOC */
}

/* trước while (1): ADC1_Init();  Trong while (1): */
uint16_t raw = ADC1_Read();
printf("ADC = %4u, V = %lu mV\r\n", raw, (uint32_t)raw * 3300 / 4095);
HAL_Delay(500);
```

- Giải thích: vòng `while` chờ EOC chính là điều `HAL_ADC_PollForConversion` làm. Thêm giới hạn thời gian cho vòng chờ nếu muốn an toàn.
- Kiểm tra: kết quả giống Phần A, chênh vài đơn vị.

**Bước 9. Đối chiếu HAL và CMSIS.**

| Việc cần làm | HAL | CMSIS |
| --- | --- | --- |
| Bật clock | `__HAL_RCC_ADC1_CLK_ENABLE()` | `RCC->APB2ENR \|= RCC_APB2ENR_ADC1EN` |
| Chân Analog | `HAL_GPIO_Init`, `GPIO_MODE_ANALOG` | `GPIOA->MODER` = 11 |
| Chọn kênh | `HAL_ADC_ConfigChannel` | `ADC1->SQR3` |
| Thời gian lấy mẫu | trường `SamplingTime` | `ADC1->SMPR2` |
| Bắt đầu chuyển đổi | `HAL_ADC_Start` | `ADC_CR2_SWSTART` |
| Chờ xong | `HAL_ADC_PollForConversion` | chờ `ADC_SR_EOC` |
| Đọc kết quả | `HAL_ADC_GetValue` | `ADC1->DR` |

### 11A.9. Kết quả mong đợi

| Điểm đo | Đồng hồ | ADC dự kiến | mV in ra |
| --- | --- | --- | --- |
| Cầu phân áp 1 (10 kΩ, 10 kΩ) | khoảng 1,65 V | khoảng 2048 | khoảng 1650 |
| PA1 nối GND | 0 V | 0 đến vài đơn vị | gần 0 |
| PA1 nối 3V3 | khoảng 3,3 V | khoảng 4095 | khoảng 3300 |

Sai lệch giữa mV in ra và đồng hồ dưới 3 phần trăm. Hai phần HAL và CMSIS cho kết quả chênh nhau vài đơn vị.

### 11A.10. Câu hỏi và đáp án gợi ý

1. Một lần chuyển đổi mất bao lâu với cấu hình này? (96 chu kỳ / 21 MHz, khoảng 4,57 µs.)
2. Nếu đổi sang 480 chu kỳ lấy mẫu thì mất bao lâu? (492 / 21 MHz, khoảng 23,4 µs.)
3. Điều gì xảy ra nếu quên đặt PA1 ở chế độ Analog? (Chân ở chế độ input số. Vẫn đọc được nhưng tăng dòng tiêu thụ và dễ nhiễu khi điện áp ở mức giữa.)
4. Cờ EOC được xóa bằng cách nào? (Đọc `ADC1->DR`.)

### 11A.11. Lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| Giá trị luôn bằng 0 | PA1 chưa nối nguồn tín hiệu, hoặc chưa nối GND chung | Đo lại bằng đồng hồ, kiểm tra GND |
| Giá trị dao động mạnh | Chân hở, điện trở nguồn quá lớn, lấy mẫu quá ngắn | Nối chắc chân, thêm tụ 100 nF, tăng thời gian lấy mẫu |
| `HAL_TIMEOUT` | Chưa gọi `HAL_ADC_Start` hoặc ADC chưa bật clock | Kiểm tra thứ tự gọi và cấu hình |
| Bản CMSIS không đọc được | Quên bật clock ADC1 hoặc bit ADON | Đọc lại bước 7 |
| Terminal không có chữ | Sai baud, đảo TX và RX, thiếu GND chung | Kiểm tra lại dây USB-TTL |

### 11A.12. Bài tập mở rộng

- Đọc 16 lần liên tiếp, lấy trung bình, so sánh độ ổn định với một lần đọc.
- Đo thời gian một lần `HAL_ADC_PollForConversion` bằng cách đảo chân LED trước và sau, quan sát bằng oscilloscope.
- Đổi Resolution sang 8 bit, so sánh giá trị đọc và độ phân giải.

## Bài 11B. ADC một kênh, Interrupt

### 11B.1. Mục tiêu và đầu ra

- Hiểu EOC phát sinh ngắt và HAL gọi hàm callback.
- Dùng `HAL_ADC_Start_IT` và `HAL_ADC_ConvCpltCallback`.
- Viết chương trình không chờ chặn: vòng lặp chính vẫn làm việc khác trong lúc ADC chuyển đổi.
- Đầu ra: LED D1 nhấp nháy đều đồng thời với việc in giá trị ADC.

### 11B.4. Kết cấu riêng

Chuỗi sự kiện của một lần đọc:

| Thứ tự | Việc xảy ra | Ai làm |
| --- | --- | --- |
| 1 | Ra lệnh `HAL_ADC_Start_IT` | `main` |
| 2 | ADC chuyển đổi xong, cờ EOC lên | Phần cứng ADC |
| 3 | NVIC gọi `ADC_IRQHandler` | Phần cứng NVIC |
| 4 | `HAL_ADC_IRQHandler` xử lý, gọi callback | HAL |
| 5 | `HAL_ADC_ConvCpltCallback` đọc `DR`, đặt cờ `adc_ready` | Người dùng |
| 6 | Vòng lặp chính thấy cờ, in kết quả | `main` |

Trong lúc ADC chuyển đổi, `main` tiếp tục chạy phần đảo LED.

### 11B.7. Cấu hình CubeMX bổ sung

Giữ cấu hình 11A, thêm:

| Mục | Giá trị | Giải thích |
| --- | --- | --- |
| NVIC Settings, ADC1, ADC2 and ADC3 global interrupts | Enabled | Cho phép ADC phát ngắt |
| Preemption Priority | 1 | Thấp hơn ngắt thời gian thực nhưng cao hơn SysTick (SysTick của HAL mặc định mức 15) |

CubeMX tự thêm `ADC_IRQHandler` vào `stm32f4xx_it.c`.

### 11B.8. Các bước thực hành

**Bước 1. Nhân bản project 11A và bật ngắt ADC.**

- Việc làm: nhân bản thành `Lab11B_ADC_IRQ`, bật ngắt ADC trong NVIC, sinh lại mã.
- Kiểm tra: trong `stm32f4xx_it.c` có hàm `ADC_IRQHandler`.

**Bước 2. Đọc hàm xử lý ngắt.**

- Việc làm: mở `stm32f4xx_it.c`.
- Giải thích: hàm chỉ gọi `HAL_ADC_IRQHandler(&hadc1)`. Hàm HAL này kiểm tra cờ EOC rồi gọi `HAL_ADC_ConvCpltCallback`. Với chế độ chuyển đổi đơn, HAL tự tắt ngắt EOC sau mỗi lần, nên mỗi chu kỳ phải gọi lại `HAL_ADC_Start_IT`.

```c
void ADC_IRQHandler(void)
{
  HAL_ADC_IRQHandler(&hadc1);
}
```

**Bước 3. Viết callback.**

```c
/* USER CODE BEGIN PV */
volatile uint16_t adc_raw   = 0;
volatile uint8_t  adc_ready = 0;
static uint32_t   t_adc = 0, t_led = 0;
/* USER CODE END PV */

/* USER CODE BEGIN 4 */
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    adc_raw   = HAL_ADC_GetValue(hadc);   /* đọc DR, xóa EOC */
    adc_ready = 1;                        /* báo cho main */
  }
}
/* USER CODE END 4 */
```

- Giải thích: callback chạy trong ngữ cảnh ngắt nên chỉ làm việc ngắn: đọc giá trị, đặt cờ. Biến dùng chung giữa callback và `main` phải khai báo `volatile`. Không gọi `printf` trong callback.
- Kiểm tra: dịch không lỗi.

**Bước 4. Viết vòng lặp chính không chặn.**

```c
/* trong while (1), giữa USER CODE BEGIN 3 và USER CODE END 3 */
uint32_t now = HAL_GetTick();

if (now - t_adc >= 500)               /* mỗi 500 ms ra lệnh đọc */
{
  t_adc = now;
  HAL_ADC_Start_IT(&hadc1);
}

if (now - t_led >= 100)               /* mỗi 100 ms đảo LED D1 */
{
  t_led = now;
  HAL_GPIO_TogglePin(LED_D1_GPIO_Port, LED_D1_Pin);
}

if (adc_ready)                        /* callback đã báo xong */
{
  adc_ready = 0;
  printf("ADC = %4u, V = %lu mV\r\n", adc_raw, (uint32_t)adc_raw * 3300 / 4095);
}
```

- Giải thích: hai việc định kỳ dùng `HAL_GetTick` (Bài 05), nên không có `HAL_Delay` chặn chương trình.

**Bước 5. Nạp và quan sát.**

- Kiểm tra: LED D1 nhấp nháy 5 lần mỗi giây, terminal vẫn in một dòng mỗi 500 ms. So với 11A: ở 11A mọi thứ phải chờ `HAL_Delay`.

**Bước 6. Thí nghiệm (giáo viên làm mẫu).**

- Bỏ từ khóa `volatile` ở `adc_ready`, đặt mức tối ưu O2, quan sát cờ không được cập nhật trong vòng lặp. Giải thích: trình biên dịch giữ giá trị cũ trong thanh ghi CPU.
- Xóa dòng `HAL_ADC_GetValue` trong callback, quan sát chương trình treo hoặc ngắt lặp lại. Giải thích: EOC không được xóa.

### 11B.9. Kết quả mong đợi

| Hiện tượng | Giá trị |
| --- | --- |
| ADC cầu phân áp 1 | khoảng 2048, 1650 mV |
| LED D1 | nhấp nháy 5 Hz, không ngắt quãng khi in |
| Chu kỳ in | 500 ms |

### 11B.10. Câu hỏi và đáp án gợi ý

1. Callback chạy trong ngữ cảnh nào? (Ngữ cảnh ngắt, có độ ưu tiên cao hơn vòng lặp chính.)
2. Vì sao `adc_raw` phải là `volatile`? (Trình biên dịch không biết callback sửa biến, có thể giữ giá trị cũ.)
3. Quên bật ngắt ADC trong NVIC thì sao? (Callback không bao giờ chạy, `adc_ready` luôn bằng 0.)
4. Gọi `printf` trong callback có vấn đề gì? (UART chờ lâu, chặn các ngắt có ưu tiên thấp hơn.)

### 11B.11. Lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| Callback không chạy | Chưa bật ngắt ADC, hoặc sinh lại mã làm mất `HAL_ADC_IRQHandler` | Kiểm tra NVIC và `stm32f4xx_it.c` |
| Chỉ đo được một lần | Không gọi lại `HAL_ADC_Start_IT` | Gọi mỗi chu kỳ |
| Chương trình treo trong ngắt | Callback không đọc `DR` | Gọi `HAL_ADC_GetValue` |
| Giá trị không đổi | Thiếu `volatile` | Thêm `volatile` |

### 11B.12. Bài tập mở rộng

- Bật Continuous Conversion Mode, đếm số lần callback trong 1 giây, giải thích số đếm và tải CPU.
- Đặt ngưỡng 2048: `adc_raw` lớn hơn ngưỡng thì bật LED D1, ngược lại tắt.

## Bài 11C. ADC nhiều kênh, không Scan Mode

### 11C.1. Mục tiêu và đầu ra

- Hiểu ADC1 chỉ có một bộ chuyển đổi dùng chung cho nhiều kênh (qua bộ chọn kênh).
- Chọn kênh bằng phần mềm trước mỗi lần chuyển đổi với `HAL_ADC_ConfigChannel`.
- Viết một hàm đọc một kênh dùng lại được.
- Đầu ra: terminal in đồng thời giá trị PA1 và PA2, kèm thời gian đọc hai kênh.

### 11C.4. Kết cấu riêng

```
ADC_ReadChannel(ch):
  ConfigChannel (Rank 1 = ch)  -> HAL_ADC_Start -> PollForConversion -> GetValue -> HAL_ADC_Stop

main: ch1 = ADC_ReadChannel(IN1);  ch2 = ADC_ReadChannel(IN2);  printf
```

Không Scan Mode nghĩa là mỗi lần chuyển đổi chỉ xử lý một kênh ở Rank 1. Muốn đọc kênh khác phải đổi kênh ở Rank 1 rồi chuyển đổi lại. Cách này linh hoạt (chọn kênh bất kỳ lúc nào) nhưng tốn thời gian CPU cho mỗi lần cấu hình.

### 11C.7. Cấu hình CubeMX bổ sung

Bật IN1 và IN2 (PA1, PA2 chuyển sang Analog). Các tham số:

| Tham số | Giá trị | Giải thích |
| --- | --- | --- |
| Scan Conversion Mode | Disabled | Mỗi lần chỉ một kênh |
| Continuous Conversion Mode | Disabled | CPU ra lệnh từng lần |
| Number Of Conversion | 1 | Chuỗi một phần tử |
| Rank 1 | Channel 1, 84 Cycles | Giá trị khởi đầu, mã sẽ đổi kênh khi chạy |

### 11C.8. Các bước thực hành

**Bước 1. Nhân bản project 11A (bản HAL) thành `Lab11C_ADC_MultiChannel`.** Bật thêm IN2, sinh lại mã. Kiểm tra: PA2 hiện nhãn `ADC1_IN2`.

**Bước 2. Lắp thêm cầu phân áp 2** (10 kΩ trên, 22 kΩ dưới) vào PA2. Kiểm tra bằng đồng hồ, khoảng 2,27 V.

**Bước 3. Viết hàm đọc một kênh.**

```c
/* USER CODE BEGIN 4 */
static uint16_t ADC_ReadChannel(uint32_t channel)
{
  ADC_ChannelConfTypeDef cfg = {0};
  uint16_t value = 0;

  cfg.Channel      = channel;                      /* kênh cần đọc */
  cfg.Rank         = 1;                            /* luôn đặt ở Rank 1 */
  cfg.SamplingTime = ADC_SAMPLETIME_84CYCLES;
  if (HAL_ADC_ConfigChannel(&hadc1, &cfg) != HAL_OK)
  {
    Error_Handler();
  }

  HAL_ADC_Start(&hadc1);
  if (HAL_ADC_PollForConversion(&hadc1, 10) == HAL_OK)
  {
    value = (uint16_t)HAL_ADC_GetValue(&hadc1);
  }
  HAL_ADC_Stop(&hadc1);
  return value;
}
/* USER CODE END 4 */
```

- Giải thích: `HAL_ADC_ConfigChannel` ghi kênh vào `SQR3` (Rank 1) và thời gian lấy mẫu vào `SMPR`. Các trường: `Channel` (macro `ADC_CHANNEL_x`), `Rank` (vị trí trong chuỗi, bắt đầu từ 1), `SamplingTime`, `Offset` (không dùng ở F4, để 0).
- Kiểm tra: dịch không lỗi.

**Bước 4. Đọc hai kênh trong vòng lặp.**

```c
/* trong while (1), giữa USER CODE BEGIN 3 và USER CODE END 3 */
uint32_t t0  = micros();                           /* us_timer, Bài 07 */
uint16_t ch1 = ADC_ReadChannel(ADC_CHANNEL_1);     /* PA1 */
uint16_t ch2 = ADC_ReadChannel(ADC_CHANNEL_2);     /* PA2 */
uint32_t dt  = micros() - t0;

printf("PA1 = %4u (%4lu mV) | PA2 = %4u (%4lu mV) | %lu us\r\n",
       ch1, (uint32_t)ch1 * 3300 / 4095,
       ch2, (uint32_t)ch2 * 3300 / 4095, dt);
HAL_Delay(500);
```

- Giải thích: `micros()` lấy từ module `us_timer` của Bài 07. Nếu chưa có module này, bỏ phần đo thời gian.

**Bước 5. Quan sát.** Đổi dây giữa hai cầu, hai giá trị đổi chỗ.

**Bước 6. Thí nghiệm (giáo viên làm mẫu).** Bỏ lời gọi `HAL_ADC_ConfigChannel`, quan sát hai giá trị trùng nhau. Giải thích: ADC vẫn đọc kênh được cấu hình lần đầu.

### 11C.9. Kết quả mong đợi

| Kênh | Đồng hồ | ADC dự kiến | mV in ra |
| --- | --- | --- | --- |
| PA1 (cầu 10 kΩ, 10 kΩ) | khoảng 1,65 V | khoảng 2048 | khoảng 1650 |
| PA2 (cầu 10 kΩ, 22 kΩ) | khoảng 2,27 V | khoảng 2815 | khoảng 2270 |

Thời gian đọc hai kênh là vài chục µs, lớn hơn nhiều so với 2 × 4,57 µs vì còn thời gian cấu hình kênh và các lệnh HAL.

### 11C.10. Câu hỏi và đáp án gợi ý

1. Vì sao hai kênh phải đọc lần lượt, không đọc cùng lúc được? (ADC1 chỉ có một bộ SAR.)
2. Thời gian chuyển đổi thuần của hai kênh là bao nhiêu? (2 × 4,57 µs. Phần còn lại là chi phí phần mềm.)
3. Bỏ `HAL_ADC_ConfigChannel` thì sao? (Luôn đọc kênh đã cấu hình lần cuối, hai giá trị trùng.)

### 11C.11. Lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| Hai kênh cùng giá trị | Không đổi Rank 1 giữa hai lần đọc | Gọi `ConfigChannel` trong hàm đọc |
| Kênh sau lệch theo kênh trước | Nguồn có trở kháng cao, lấy mẫu ngắn | Tăng lên 144 hoặc 480 chu kỳ, thêm tụ 100 nF |
| `Error_Handler` bị gọi | Quên bật kênh trong CubeMX hoặc sai macro kênh | Kiểm tra lại IN1, IN2 và `ADC_CHANNEL_x` |

### 11C.12. Bài tập mở rộng

- Thêm kênh PA3 (`ADC_CHANNEL_3`) bằng một lời gọi `ADC_ReadChannel` nữa.
- Đo thời gian đọc ba kênh. Ước lượng phần trăm CPU dùng cho ADC nếu cần đọc mỗi 1 ms.

## Bài 11D. ADC nhiều kênh, Scan Mode + Interrupt

### 11D.1. Mục tiêu và đầu ra

- Hiểu Scan Mode: ADC tự chuyển đổi lần lượt các Rank trong chuỗi đã cấu hình.
- Cấu hình chuỗi hai Rank trong CubeMX.
- Phân biệt kết quả từng kênh trong callback theo thứ tự Rank.
- Đầu ra: terminal in hai giá trị đúng thứ tự, sinh viên giải thích được khi đổi thứ tự Rank.

### 11D.4. Kết cấu riêng

Một lần `HAL_ADC_Start_IT` khởi động cả chuỗi. Callback chạy hai lần cho một chuỗi:

| Thứ tự | Việc xảy ra | Kết quả được lưu |
| --- | --- | --- |
| 1 | `HAL_ADC_Start_IT` | Không |
| 2 | Rank 1 (PA1) xong, EOC, callback lần 1 | `adc_val[0]` |
| 3 | Rank 2 (PA2) xong, EOC, callback lần 2 | `adc_val[1]`, đặt `scan_done` |
| 4 | `main` thấy cờ, gọi `HAL_ADC_Stop_IT`, in kết quả | Không |

ADC1 chỉ có một thanh ghi `DR`. Kết quả Rank 2 ghi đè Rank 1, nên callback phải đọc `DR` ngay sau mỗi kênh. Nếu đọc chậm, cờ OVR lên và mất dữ liệu.

### 11D.7. Cấu hình CubeMX bổ sung

| Tham số | Giá trị | Giải thích |
| --- | --- | --- |
| Scan Conversion Mode | Enabled | ADC tự chuyển kênh theo chuỗi |
| Continuous Conversion Mode | Disabled | Mỗi lần ra lệnh chạy một chuỗi |
| DMA Continuous Requests | Disabled | Chưa dùng DMA |
| End Of Conversion Selection | EOC flag at the end of single conversion | Có ngắt sau mỗi kênh, để lấy kết quả từng kênh |
| Number Of Conversion | 2 | Chuỗi hai Rank |
| Rank 1 | Channel 1, 84 Cycles | PA1 |
| Rank 2 | Channel 2, 84 Cycles | PA2 |
| NVIC ADC global interrupt | Enabled | Như 11B |

### 11D.8. Các bước thực hành

**Bước 1. Nhân bản project 11B thành `Lab11D_ADC_Scan_IRQ`.** Đặt các tham số như bảng 11D.7. Sinh lại mã. Kiểm tra: CubeMX hiện hai mục Rank 1 và Rank 2.

**Bước 2. Viết callback theo Rank.**

```c
/* USER CODE BEGIN PV */
#define NUM_CH  2

volatile uint16_t adc_val[NUM_CH];   /* [0] = Rank 1 = PA1, [1] = Rank 2 = PA2 */
volatile uint8_t  rank_idx  = 0;
volatile uint8_t  scan_done = 0;
static uint32_t   t_adc = 0;
/* USER CODE END PV */

/* USER CODE BEGIN 4 */
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc)
{
  if (hadc->Instance == ADC1)
  {
    adc_val[rank_idx] = HAL_ADC_GetValue(hadc);   /* đọc DR ngay */
    rank_idx++;
    if (rank_idx >= NUM_CH)                       /* hết chuỗi */
    {
      rank_idx  = 0;
      scan_done = 1;
    }
  }
}
/* USER CODE END 4 */
```

- Giải thích: biến `rank_idx` cho biết callback lần này ứng với Rank nào. Thứ tự Rank trong CubeMX quyết định chỉ số của mảng.

**Bước 3. Viết vòng lặp chính.**

```c
/* trong while (1), giữa USER CODE BEGIN 3 và USER CODE END 3 */
if (HAL_GetTick() - t_adc >= 500)
{
  t_adc     = HAL_GetTick();
  rank_idx  = 0;
  scan_done = 0;
  HAL_ADC_Start_IT(&hadc1);                      /* bắt đầu một chuỗi */
}

if (scan_done)
{
  scan_done = 0;
  HAL_ADC_Stop_IT(&hadc1);                       /* sẵn sàng cho chuỗi sau */
  printf("PA1 = %4u | PA2 = %4u\r\n", adc_val[0], adc_val[1]);
}
```

- Giải thích: `HAL_ADC_Stop_IT` tắt ngắt và ADC sau mỗi chuỗi, `HAL_ADC_Start_IT` bật lại ở chu kỳ sau.

**Bước 4. Nạp, quan sát.** Kiểm tra: PA1 khoảng 2048, PA2 khoảng 2815.

**Bước 5. Đổi thứ tự Rank.** Trong CubeMX đặt Rank 1 là Channel 2, Rank 2 là Channel 1, sinh lại mã, nạp. Giải thích: `adc_val[0]` và `adc_val[1]` đổi chỗ, vì mảng được ghi theo thứ tự Rank.

**Bước 6. Thí nghiệm (giáo viên làm mẫu).** Đổi End Of Conversion Selection thành "EOC flag at the end of all conversions". Quan sát callback chỉ chạy một lần mỗi chuỗi và chỉ có kết quả Rank 2. Giải thích: cờ EOC chỉ lên sau cả chuỗi, `DR` chỉ còn giá trị cuối. Đây là lý do cần DMA ở bài 11E.

### 11D.9. Kết quả mong đợi

| Hiện tượng | Giá trị |
| --- | --- |
| `adc_val[0]` (Rank 1, PA1) | khoảng 2048 |
| `adc_val[1]` (Rank 2, PA2) | khoảng 2815 |
| Số lần callback mỗi chuỗi | 2 |
| Đổi Rank | Hai giá trị đổi chỗ |

### 11D.10. Câu hỏi và đáp án gợi ý

1. Callback chạy mấy lần cho một chuỗi hai kênh? (Hai lần, với EOC sau mỗi kênh.)
2. Làm sao biết kết quả trong callback thuộc kênh nào? (Theo thứ tự Rank, dùng biến đếm.)
3. Điều gì xảy ra nếu callback đọc `DR` quá chậm? (Cờ OVR, mất dữ liệu.)
4. Scan Mode khác bài 11C ở điểm nào? (Cấu hình chuỗi một lần, ADC tự chuyển kênh, không cần phần mềm chọn kênh.)

### 11D.11. Lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| Hai giá trị đổi chỗ | Rank khác thứ tự sinh viên giả định | Xem lại bảng Rank |
| Hai kênh giống nhau | Number Of Conversion là 1, hoặc chưa bật Scan | Kiểm tra lại 11D.7 |
| Callback chỉ chạy một lần mỗi chuỗi | EOC đang chọn sau cả chuỗi | Chọn sau từng kênh |
| Dữ liệu lệch kênh sau một thời gian | Quên đặt `rank_idx = 0` trước mỗi chuỗi | Đặt lại trước `HAL_ADC_Start_IT` |
| Callback không chạy | Chưa bật ngắt ADC | Kiểm tra NVIC |

### 11D.12. Bài tập mở rộng

- Thêm kênh thứ ba (PA3) vào Rank 3, sửa `NUM_CH` và Number Of Conversion.
- Bật Continuous Conversion Mode, đếm số lần callback mỗi giây, nhận xét tải CPU.
- Đặt Rank 1 lấy mẫu 480 chu kỳ, Rank 2 giữ 84 chu kỳ. Giải thích vì sao mỗi Rank có thể có thời gian lấy mẫu riêng.

## Bài 11E. ADC nhiều kênh, Scan Mode + DMA

### 11E.1. Mục tiêu và đầu ra

- Dùng DMA chép kết quả từ `ADC1->DR` vào mảng trong RAM, không cần CPU can thiệp.
- Cấu hình DMA chế độ Circular, kết hợp Scan Mode và Continuous Conversion.
- Đọc dữ liệu hai kênh từ mảng xen kẽ, tính trung bình nhiều mẫu để giảm nhiễu.
- Đầu ra: terminal in giá trị mới nhất và giá trị trung bình của hai kênh, LED D1 vẫn nhấp nháy đều.

### 11E.4. Kết cấu riêng

```
ADC1 (Scan + Continuous) quét PA1, PA2 liên tục
   |  mỗi kênh xong, ADC phát yêu cầu DMA
   v
DMA2 Stream 0: chép DR -> adc_buf[i]   (hết mảng thì quay về đầu: Circular)
   v
main: đọc adc_buf, tính trung bình, printf
```

Dữ liệu trong mảng xếp xen kẽ theo Rank. Với NUM\_CH = 2 và NUM\_SAMPLES = 16:

| Chỉ số `adc_buf` | Nội dung |
| --- | --- |
| 0, 2, 4, ..., 30 | PA1 (Rank 1), lần lấy mẫu 0 đến 15 |
| 1, 3, 5, ..., 31 | PA2 (Rank 2), lần lấy mẫu 0 đến 15 |

Công thức truy cập: `adc_buf[i * NUM_CH + ch]`. Một vòng quét hai kênh mất khoảng 2 × 4,57 = 9,1 µs, nên mảng 32 phần tử được ghi đầy sau khoảng 146 µs.

### 11E.7. Cấu hình CubeMX bổ sung

Tham số ADC:

| Tham số | Giá trị | Giải thích |
| --- | --- | --- |
| Scan Conversion Mode | Enabled | Chuyển đổi theo chuỗi Rank |
| Continuous Conversion Mode | Enabled | Hết chuỗi tự bắt đầu lại, không cần CPU ra lệnh |
| DMA Continuous Requests | Enabled | ADC tiếp tục phát yêu cầu DMA ở các vòng sau (bit DDS). Nếu tắt, DMA chỉ chạy một lượt |
| End Of Conversion Selection | EOC flag at the end of single conversion | Yêu cầu DMA sau mỗi kênh |
| Number Of Conversion | 2 | Rank 1 là Channel 1, Rank 2 là Channel 2 |

Trong ADC1, tab DMA Settings, nhấn Add:

| Tham số | Giá trị | Giải thích |
| --- | --- | --- |
| DMA Request | ADC1 | Tự gán DMA2 Stream 0, Channel 0 theo bảng DMA của F407 |
| Direction | Peripheral To Memory | Từ `DR` vào RAM |
| Mode | Circular | Hết mảng quay về đầu, luôn có mẫu mới |
| Peripheral Increment | Tắt | Địa chỉ `DR` cố định |
| Memory Increment | Bật | Mỗi lần ghi sang phần tử kế tiếp của mảng |
| Data Width (Peripheral, Memory) | Half Word, Half Word | Dữ liệu ADC 12 bit nằm trong 16 bit |
| Priority | Low | Chỉ có một luồng DMA |

NVIC: ngắt DMA2 Stream 0 được CubeMX bật tự động. Không cần bật ngắt ADC riêng.

### 11E.8. Các bước thực hành

**Bước 1. Nhân bản project 11D thành `Lab11E_ADC_Scan_DMA`.** Đặt các tham số theo 11E.7. Sinh lại mã.

**Bước 2. Kiểm tra thứ tự khởi tạo.** Mở `main.c`, xác nhận `MX_DMA_Init()` được gọi trước `MX_ADC1_Init()`. Giải thích: nếu đảo thứ tự, DMA chưa sẵn sàng khi ADC được cấu hình và DMA không hoạt động. Đây là lỗi hay gặp khi tự sắp xếp lại mã.

**Bước 3. Viết mã.**

```c
/* USER CODE BEGIN PV */
#define NUM_CH       2
#define NUM_SAMPLES  16
#define BUF_LEN      (NUM_CH * NUM_SAMPLES)

volatile uint16_t adc_buf[BUF_LEN];     /* adc_buf[i * NUM_CH + ch] */
static uint32_t   t_print = 0, t_led = 0;
/* USER CODE END PV */

/* USER CODE BEGIN 2 */
HAL_ADC_Start_DMA(&hadc1, (uint32_t *)adc_buf, BUF_LEN);   /* chạy một lần */
/* USER CODE END 2 */

/* USER CODE BEGIN 4 */
static void ADC_Average(uint32_t *avg)
{
  uint32_t sum[NUM_CH] = {0};

  for (uint32_t i = 0; i < NUM_SAMPLES; i++)
    for (uint32_t ch = 0; ch < NUM_CH; ch++)
      sum[ch] += adc_buf[i * NUM_CH + ch];

  for (uint32_t ch = 0; ch < NUM_CH; ch++)
    avg[ch] = sum[ch] / NUM_SAMPLES;
}
/* USER CODE END 4 */

/* trong while (1), giữa USER CODE BEGIN 3 và USER CODE END 3 */
uint32_t now = HAL_GetTick();

if (now - t_led >= 100)
{
  t_led = now;
  HAL_GPIO_TogglePin(LED_D1_GPIO_Port, LED_D1_Pin);
}

if (now - t_print >= 500)
{
  uint32_t avg[NUM_CH];
  t_print = now;
  ADC_Average(avg);
  printf("Moi nhat: %4u %4u | Trung binh: %4lu %4lu\r\n",
         adc_buf[0], adc_buf[1], avg[0], avg[1]);
}
```

- Giải thích: tham số thứ ba của `HAL_ADC_Start_DMA` là số phần tử (không phải số byte). Dòng `HAL_ADC_Start_DMA` chỉ gọi một lần, sau đó ADC và DMA tự chạy. Ép kiểu `(uint32_t *)` là cách HAL khai báo tham số, dữ liệu vẫn là `uint16_t`.

**Bước 4. Nạp, quan sát.** Terminal in giá trị mới nhất và trung bình xấp xỉ nhau (khoảng 2048 và 2815). LED D1 nhấp nháy đều.

**Bước 5. Xem mảng tự cập nhật.** Chạy debug, mở Live Expressions, thêm `adc_buf`. Mảng thay đổi liên tục dù không có dòng mã nào ghi vào. Giải thích: DMA ghi, CPU không tham gia.

**Bước 6. Thí nghiệm (giáo viên làm mẫu).**

- Đổi Mode từ Circular sang Normal: mảng chỉ được ghi một lượt rồi đứng yên.
- Tắt DMA Continuous Requests: DMA chỉ chạy một lượt dù ADC vẫn chạy.
- Đổi Memory Data Width sang Byte: các giá trị sai, vì mỗi lần ghi chỉ lấy 8 bit.

**Bước 7. Đo tải của callback.** Thêm hai callback để đếm trong 1 giây:

```c
volatile uint32_t half_cnt = 0, full_cnt = 0;
void HAL_ADC_ConvHalfCpltCallback(ADC_HandleTypeDef *hadc) { half_cnt++; }
void HAL_ADC_ConvCpltCallback(ADC_HandleTypeDef *hadc)     { full_cnt++; }
```

Giải thích: DMA ngắt khi ghi xong nửa mảng và cả mảng, khoảng 13,7 nghìn lần mỗi giây dù chương trình không dùng dữ liệu. Muốn giảm tải, tắt ngắt DMA2 Stream 0 (dữ liệu vẫn được chép) hoặc tăng thời gian lấy mẫu lên 480 chu kỳ. Hai callback này cũng cho phép xử lý từng nửa mảng trong khi DMA ghi nửa kia (ping-pong).

### 11E.9. Kết quả mong đợi

| Hiện tượng | Giá trị |
| --- | --- |
| Giá trị mới nhất | PA1 khoảng 2048, PA2 khoảng 2815 |
| Trung bình 16 mẫu | Gần giá trị mới nhất, dao động ít hơn |
| LED D1 | Nhấp nháy 5 Hz đều |
| `adc_buf` trong debugger | Tự cập nhật |
| Số lần `half_cnt` trong 1 s | Khoảng 13 nghìn (khi chưa tắt ngắt DMA) |

### 11E.10. Câu hỏi và đáp án gợi ý

1. DMA khác ngắt ở điểm nào khi thu dữ liệu ADC? (DMA chép dữ liệu không cần CPU chạy mã. Ngắt thì CPU phải chạy mã mỗi lần.)
2. Vì sao chọn Half Word? (Dữ liệu ADC 12 bit, chứa trong 16 bit.)
3. Phần tử nào của `adc_buf` thuộc PA2? (Các chỉ số lẻ: 1, 3, 5, ...)
4. Nếu tắt Circular thì sao? (DMA dừng sau khi đầy mảng một lần.)
5. Quên bật DMA Continuous Requests thì sao? (Mảng chỉ được ghi một lượt rồi đứng yên.)

### 11E.11. Lỗi thường gặp

| Hiện tượng | Nguyên nhân thường gặp | Cách xử lý |
| --- | --- | --- |
| Mảng toàn số 0 | `MX_DMA_Init` chạy sau `MX_ADC1_Init`, hoặc chưa gọi `HAL_ADC_Start_DMA` | Kiểm tra thứ tự và lời gọi |
| Mảng chỉ cập nhật một lần | Thiếu DMA Continuous Requests, hoặc DMA không ở Circular | Kiểm tra lại 11E.7 |
| Hai kênh lẫn lộn | Đọc `adc_buf[i]` mà quên nhân `NUM_CH` | Dùng `adc_buf[i * NUM_CH + ch]` |
| Giá trị nhảy lung tung | Memory Data Width là Byte hoặc Word | Đặt Half Word |
| Chương trình chậm | Tần suất ngắt DMA quá cao | Tắt ngắt DMA hoặc tăng thời gian lấy mẫu |

### 11E.12. Bài tập mở rộng

- Dùng hai callback Half và Complete để xử lý từng nửa mảng, đếm số lần mỗi callback chạy trong 1 giây.
- Thêm kênh thứ ba, sửa `NUM_CH` và Number Of Conversion, kiểm tra thứ tự dữ liệu.
- Đọc nhiệt độ chip (`ADC_CHANNEL_TEMPSENSOR`, thời gian lấy mẫu từ 144 chu kỳ trở lên), tra công thức quy đổi trong tài liệu của hãng.

## 13. Đóng gói module `adc_dma` và liên kết project

Sau 11E, đóng gói thành module để các bài và project dùng lại, không gọi trực tiếp HAL từ ứng dụng.

```c
/* adc_dma.h */
void     adc_dma_init(void);             /* bắt đầu ADC + DMA, gọi một lần */
uint16_t adc_get_raw(uint8_t ch);        /* trung bình raw của kênh ch (0 là Rank 1) */
uint32_t adc_get_mv(uint8_t ch);         /* mV, dùng Vref 3300 mV */
```

| Quy tắc | Giải thích |
| --- | --- |
| Ứng dụng chỉ gọi `adc_get_mv`, `adc_get_raw` | `hadc1`, `adc_buf` ẩn trong `adc_dma.c` |
| Chỉ số kênh bằng Rank trừ 1 | Thêm kênh chỉ cần sửa `ADC_NUM_CH` và CubeMX |
| Hàm đọc không chờ | Chỉ tính trung bình mảng đã có, không chặn |

Trong project, `adc_dma` được gọi từ `sched` (Bài 05), chu kỳ 100 ms, đưa số đo vào máy trạng thái ứng dụng. Các bài tiếp theo của bài 11 viết theo cùng khuôn: 11F kích ADC bằng Timer (TRGO từ Bài 07H), 11G cảm biến nhiệt độ chip và Vrefint, 11H DAC, 11I hoàn thiện module.

## 14. So sánh các phương pháp

| Tiêu chí | 11A Polling | 11B Interrupt | 11C Nhiều kênh không Scan | 11D Scan + Interrupt | 11E Scan + DMA |
| --- | --- | --- | --- | --- | --- |
| Số kênh | 1 | 1 | Nhiều, tuần tự | Nhiều, theo Rank | Nhiều, theo Rank |
| CPU lúc chuyển đổi | Đứng chờ | Làm việc khác | Đứng chờ | Làm việc khác | Làm việc khác |
| Số lần CPU chạy mã cho mỗi chuỗi | 1 | 1 | Bằng số kênh | Bằng số kênh | Gần như không |
| Nguy cơ mất dữ liệu | Thấp | Thấp | Thấp | Có thể overrun | Không |
| Độ khó | Thấp | Trung bình | Thấp | Trung bình | Cao |
| Phù hợp | Đọc thỉnh thoảng | Đọc theo sự kiện | Ít kênh, tốc độ thấp | Vài kênh, tốc độ vừa | Nhiều kênh, liên tục |

## 15. Phiếu đánh giá mỗi bài nhỏ

| Tiêu chí | Điểm |
| --- | --- |
| Chương trình chạy đúng, số liệu khớp đồng hồ vạn năng (sai lệch dưới 3 phần trăm) | 40 |
| Giải thích được mã nguồn và từng tham số CubeMX | 30 |
| Trả lời câu hỏi (mục 10) | 20 |
| Báo cáo: sơ đồ nối dây, bảng số liệu, nhận xét | 10 |

Bài 11A: phần CMSIS tính riêng, chương trình chạy đúng và không dùng hàm HAL của ADC.

### Danh mục kiểm tra trước giờ thực hành

- Kit và ST-Link hoạt động, nạp được chương trình mẫu.
- Mạch USB-TTL đã thử loopback (nối PA9 với PA10), terminal hiện đúng ký tự.
- Mỗi nhóm có hai cầu phân áp đã lắp sẵn, đã đo bằng đồng hồ.
- Máy tính có STM32CubeIDE, driver ST-Link, phần mềm terminal, file `retarget.c`.
- Giáo viên đã chạy thử cả 5 bài nhỏ trên kit thật và kiểm tra lại cây clock.
---

> **HỆ THỐNG THỰC HÀNH TẠI LỚP STM32F407**
> [📋 Danh mục thực hành tại lớp](README.md) | [📖 Lý thuyết Chương 11](../Ly_Thuyet/Chuong_10_Bo_Chuyen_Doi_Tuong_Tu_So_ADC_Va_DAC.md) | [🧪 Thí nghiệm Lab 11A](Lab_11A_Chuyen_Doi_ADC_Da_Kenh_Dung_DMA_Va_Phat_Song_DAC.md)

---

**Thẻ liên kết chủ đề:** `#stm32f4` `#inclass_practice` `#th11` `#adc` `#polling` `#interrupt` `#scan_mode` `#dma` `#bare_metal` `#hal` `#stm32f407vet6` `#f4ve`
