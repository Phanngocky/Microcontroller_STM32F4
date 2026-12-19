> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 4)**
> [← Lab3a](Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md) | [📖 Lý thuyết Chương 03](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20%28Mới%29%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [Bài tiếp: Lab4a →](Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md)

---

# Bài Thực hành Lab3b: Đọc nút nhấn PA0 (WK_UP), PE4 (K0), PE3 (K1) và điều khiển LED PA6 / PA7

<style>
p {
    text-align: justify;
    text-justify: inter-word;
}
</style>

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 4** (`Chương 03` – GPIO Input và Ứng dụng).
> - **Thời lượng thực hành:** 2 tiết (90 phút) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Đã học **Chương 03 (Mới)** (GPIO) và hoàn thành **Lab3a**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Thực hành đọc nút nhấn theo hai cấp độ rõ ràng:
> - **Mức cơ bản (Bare-metal tự ánh xạ thanh ghi):** Đọc 1 nút **`WK_UP` (`PA0`, Active-High)** điều khiển 1 LED **`LED1` (`PA6`, Active-Low)**.
> - **Mức mở rộng (STM32Cube HAL):** Phối hợp 3 nút **`WK_UP` (`PA0`)**, **`K0` (`PE4`)**, **`K1` (`PE3`)** điều khiển 2 LED **`PA6`/`PA7`**.
>
> Bài học minh họa thuật toán chống dội phím cơ bản kiểu **Blocking** (chờ xác nhận nhấn và chờ nhả ổn định), đo thực tế thời gian dội phím `t_bounce` trên Oscilloscope để chọn thời gian lọc phù hợp, làm nền tảng chuyển sang xử lý không chặn ở `Lab4b`.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, người học có thể:
> 1. Phân biệt rõ hai kiểu nút nhấn vật lý trên Kit F4VE: **Active-High** (`PA0`, Pull-down) và **Active-Low** (`PE4`/`PE3`, Pull-up).
> 2. Đọc thanh ghi `IDR` bằng mặt nạ bit (Bare-metal cơ bản 1 nút–1 LED) và `HAL_GPIO_ReadPin()` (HAL mở rộng 3 nút–2 LED).
> 3. Triển khai thuật toán **chống dội phím bằng phần mềm (Software Debouncing)** có xác nhận nhấn và nhả ổn định để **giảm ảnh hưởng của hiện tượng dội phím trong khoảng thời gian khảo sát** *(hiểu rõ đây là cách xử lý Blocking, chưa phù hợp ứng dụng đa tác vụ)*.
> 4. Đo thời gian dội phím thực tế `t_bounce` trên Oscilloscope và lựa chọn thời gian lọc phù hợp thay vì dùng cố định một con số cho mọi nút.

---

## 1. YÊU CẦU THIẾT BỊ VÀ CHUẨN BỊ PHẦN CỨNG

### 1.1 Danh mục thiết bị và linh kiện thực hành

| STT | Thiết bị / Linh kiện | Thông số kỹ thuật / Quy cách | Số lượng | Ghi chú |
|:---:|:---|:---|:---:|:---|
| 1 | Bo mạch vi điều khiển | Kit STM32F407VET6 (F4VE Black Board LQFP100) | 01 | Có nút WK_UP (PA0), K0 (PE4), K1 (PE3), LED1 (PA6), LED2 (PA7) |
| 2 | Mạch nạp / Gỡ lỗi | Mạch nạp ST-Link V2 rời (USB) | 01 | Cáp bus cái - cái nối qua Header P1 (SWD) |
| 3 | Máy hiện sóng (Oscilloscope) | Máy hiện sóng số 1 hoặc 2 kênh (băng thông $\ge 20\text{ MHz}$) | 01 | Kèm que đo $1\times/10\times$ để đo tín hiệu dội phím |
| 4 | Cáp cấp nguồn | Cáp Micro-USB hoặc cáp cấp nguồn 5V DC | 01 | Cấp nguồn nuôi bo mạch |
| 5 | Máy tính thực hành | Cài đặt Keil MDK-ARM v5.x hoặc STM32CubeIDE & CubeMX | 01 | Đã cài đặt ST-Link USB Driver |

### 1.2 Bảng tổng hợp các nút nhấn và LED trên Kit STM32F407VET6 (F4VE)

| Tên linh kiện trên bo mạch | Chân GPIO MCU | Chân chip (LQFP100) | Mức tích cực khi nhấn | Cấu hình trở kéo (PUPDR) | Cách đọc logic (Bare-metal) | Cách đọc logic (HAL) |
|:---|:---:|:---:|:---:|:---:|:---|:---|
| **Nút WK_UP** | **PA0** | Pin 23 | **Mức 1 (HIGH - 3.3V)** | **Pull-down** (`0b10`) | `(GPIOA->IDR & (1 << 0)) != 0` | `HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET` |
| **Nút K0** | **PE4** | Pin 3 | **Mức 0 (LOW - 0V)** | **Pull-up** (`0b01`) | `(GPIOE->IDR & (1 << 4)) == 0` | `HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET` |
| **Nút K1** | **PE3** | Pin 2 | **Mức 0 (LOW - 0V)** | **Pull-up** (`0b01`) | `(GPIOE->IDR & (1 << 3)) == 0` | `HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET` |
| **LED1 (D1)** | **PA6** | Pin 31 | **Mức 0 (SÁNG)** *(Active-Low)* | Push-Pull, No-pull | `GPIOA->BSRR = (1 << 22)` | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET)` |
| **LED2 (D3)** | **PA7** | Pin 32 | **Mức 0 (SÁNG)** *(Active-Low)* | Push-Pull, No-pull | `GPIOA->BSRR = (1 << 23)` | `HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET)` |

---

## 2. CƠ SỞ LÝ THUYẾT VÀ NGUYÊN LÝ KỸ THUẬT

### 2.1 Trạng thái Thả nổi (Floating) và vai trò của điện trở kéo

Khi một chân GPIO được cấu hình làm ngõ vào nhưng không có điện trở kéo cố định (trạng thái Floating - thả nổi), điện thế của chân sẽ dao động ngẫu nhiên theo sóng điện từ và nhiễu môi trường. Thanh ghi `IDR` sẽ đọc được giá trị chập chờn giữa 0 và 1, khiến chương trình hiểu nhầm là có sự kiện nhấn nút liên tục.

**Biện pháp phần cứng / phần mềm:** Bắt buộc kích hoạt điện trở kéo nội qua thanh ghi `PUPDR`:
- **Pull-down:** Kéo điện thế chân về mass $0\text{ V}$ khi nút chưa bấm (dùng cho nút Active-High như **WK_UP PA0**).
- **Pull-up:** Kéo điện thế chân lên nguồn $3.3\text{ V}$ khi nút chưa bấm (dùng cho nút Active-Low như **K0 PE4** và **K1 PE3**).

### 2.2 Sơ đồ nguyên lý mạch nút nhấn: Active-High vs Active-Low

Điện trở kéo nội bộ được cấu hình trong thanh ghi `PUPDR`, còn nút nhấn là phần tử đóng/ngắt kết nối chân GPIO với nguồn $3.3\text{ V}$ hoặc `GND`. Nhờ điện trở kéo, chân GPIO luôn có trạng thái logic xác định khi nút chưa nhấn.

```text
1. KIỂU ACTIVE-HIGH (Nút WK_UP chân PA0 trên Kit F4VE):
   PA0 ───────[ Nút nhấn WK_UP ]─────── 3.3V
   PA0 ─[ Pull-down nội (tham khảo ~40 kΩ) ]─ GND
   • Thả nút: PA0 nối GND qua Pull-down ──► Mức 0 (LOW - 0V)
   • Nhấn nút: PA0 nối trực tiếp 3.3V   ──► Mức 1 (HIGH - 3.3V) [TÍCH CỰC]

2. KIỂU ACTIVE-LOW (Nút K0 chân PE4 / K1 chân PE3 trên Kit F4VE):
   PE3/PE4 ───[ Nút nhấn K1/K0 ]─────── GND
   PE3/PE4 ─[ Pull-up nội (tham khảo ~40 kΩ) ]─ 3.3V
   • Thả nút: chân nối 3.3V qua Pull-up ──► Mức 1 (HIGH - 3.3V)
   • Nhấn nút: chân nối trực tiếp GND   ──► Mức 0 (LOW - 0V)  [TÍCH CỰC]
```

> [!NOTE] **Giá trị điện trở kéo nội bộ**
> Điện trở kéo nội bộ của STM32 có giá trị tương đối lớn và có dung sai theo đặc tính linh kiện. Giá trị khoảng $40\text{ k}\Omega$ chỉ mang tính tham khảo; trong thực tế cần xem thông số điện trở kéo trong datasheet.

### 2.3 Hiện tượng rung/dội phím (Key Bouncing) và giải thuật lọc số

Khi nhấn hoặc thả một nút bấm cơ khí, các lưỡi gà kim loại bên trong sẽ va chạm cơ học và dao động nảy liên hồi trước khi ổn định hoàn toàn. Giai đoạn rung này thường kéo dài vài mili-giây đến vài chục mili-giây (khoảng tham khảo $5\text{–}30\text{ ms}$, tùy loại nút nhấn). Vì CPU hoạt động với tốc độ hàng triệu lệnh/giây, nếu đọc trực tiếp, vi điều khiển sẽ ghi nhận hàng chục sự kiện chuyển đổi trạng thái giả.

```text
               TÍN HIỆU MINH HỌA KHI NHẤN NÚT (ACTIVE-HIGH)
    3.3V ───┐   ┌─┐ ┌──┐ ┌─────────────────────────────────────── (Trạng thái ổn định)
            │   │ │ │  │ │
     0V  ───┴───┴─┴─┴──┴─┴───────────────────────────────────────
            ◄─ Vùng dội phím (tham khảo ~5-25 ms) ─►◄── Trạng thái nhấn thật ──►
```

**Thuật toán chống dội phím cơ bản kiểu Blocking (Software Debouncing):**
1. **Xác nhận nhấn:** Phát hiện chân ở mức tích cực lần đầu $\rightarrow$ chờ `T_debounce` (giá trị minh họa `20 ms`, cần chọn theo $t_{\text{bounce}}$ đo thực tế) $\rightarrow$ đọc lại trạng thái chân; chỉ xác nhận nhấn hợp lệ khi mức tích cực vẫn ổn định.
2. **Xác nhận nhả:** Chờ chân chuyển về mức không tích cực $\rightarrow$ chờ `T_debounce` $\rightarrow$ đọc lại trạng thái chân và **chỉ chấp nhận nhả khi trạng thái không tích cực vẫn ổn định** (không xem việc vừa thoát khỏi vòng `while` là đã xác nhận nhả ổn định).
*(Lưu ý: Vì dùng hàm trễ và vòng `while` chờ nhả nút nên CPU bị chặn hoàn toàn; kỹ thuật không chặn sẽ được nâng cấp ở `Lab4b`.)*

---

## 3. SƠ ĐỒ KẾT NỐI VÀ ĐO KIỂM PHẦN CỨNG

```text
┌─────────────────────────────────────────────────────────────┐
│                 STM32F407VET6 (LQFP100)                     │
│                                                             │
│  [NGÕ VÀO 1 — Nút WK_UP (Active-HIGH)]                      │
│  Chân PA0 (Pin 23) ────── Nút nhấn WK_UP ─── 3.3V           │
│  Chân PA0          ─ [Pull-down nội] ─────── GND            │
│                                                             │
│  [NGÕ VÀO 2 — Nút K0 (Active-LOW)]                          │
│  Chân PE4 (Pin 3)  ────── Nút nhấn K0 ────── GND            │
│  Chân PE4          ─ [Pull-up nội] ───────── 3.3V           │
│                                                             │
│  [NGÕ VÀO 3 — Nút K1 (Active-LOW)]                          │
│  Chân PE3 (Pin 2)  ────── Nút nhấn K1 ────── GND            │
│  Chân PE3          ─ [Pull-up nội] ───────── 3.3V           │
│                                                             │
│  [NGÕ RA — LED Onboard (Active-LOW, Sink)]                  │
│  Chân PA6 (Pin 31) ─── LED1 (D1) Onboard (LOW=Sáng)         │
│  Chân PA7 (Pin 32) ─── LED2 (D3) Onboard (LOW=Sáng)         │
└─────────────────────────────────────────────────────────────┘
          │
          ├── Que đo CH1 (+) Oscilloscope: Kẹp vào chân PA0 (hoặc PE3 / PE4)
          └── Kẹp mass GND Oscilloscope: Kẹp vào cọc GND trên kit
```

> [!WARNING] **Lưu ý an toàn khi kết nối và đo kiểm**
> - Các nút nhấn sử dụng mức logic $3.3\text{ V}$; **không đưa tín hiệu $5\text{ V}$ trực tiếp vào GPIO**.
> - Mass của Oscilloscope phải nối với **GND của Kit**.
> - Khi đo `PA0` hoặc `PE3`, sử dụng đầu đo phù hợp và tránh chạm nhầm các chân lân cận.

---

## 4. PHẦN 1: BARE-METAL — TỰ ÁNH XẠ THANH GHI VÀ ĐỌC IDR

### 4.1 Mã nguồn C Bare-metal hoàn chỉnh

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB3B – PHẦN 1: BARE-METAL TỰ ÁNH XẠ THANH GHI
 * Kit mục tiêu: STM32F407VET6 (F4VE - LQFP100)
 * Nút nhấn điều khiển: PA0 (Nút WK_UP - Active-High, Pull-down)
 * LED chỉ thị: PA6 (LED1 D1 Onboard - Sink Active-Low)
 * Biên soạn: GV Phan Ngọc Kỳ – Khoa Điện-Điện tử, ĐHSPKT Đà Nẵng
 * Tham chiếu: RM0090, Ch.6 (RCC) và Ch.8 (GPIO)
 * ============================================================================== */

#include <stdint.h>

/* 1. Tự định nghĩa địa chỉ nền phần cứng */
#define PERIPH_BASE         (0x40000000UL)
#define AHB1PERIPH_BASE     (PERIPH_BASE + 0x00020000UL)
#define GPIOA_BASE          (AHB1PERIPH_BASE + 0x0000UL)  // GPIOA: 0x40020000
#define GPIOE_BASE          (AHB1PERIPH_BASE + 0x1000UL)  // GPIOE: 0x40021000
#define RCC_BASE            (AHB1PERIPH_BASE + 0x3800UL)  // RCC:   0x40023800

/* 2. Cấu trúc tự ánh xạ thanh ghi ngoại vi */
typedef struct {
    volatile uint32_t MODER;      // 0x00 – Chế độ chân
    volatile uint32_t OTYPER;     // 0x04 – Kiểu ngõ ra
    volatile uint32_t OSPEEDR;    // 0x08 – Tốc độ ngõ ra
    volatile uint32_t PUPDR;      // 0x0C – Trở kéo nội bộ
    volatile uint32_t IDR;        // 0x10 – Đọc trạng thái ngõ vào (Input Data)
    volatile uint32_t ODR;        // 0x14 – Xuất dữ liệu ngõ ra
    volatile uint32_t BSRR;       // 0x18 – Đặt/xóa bit nguyên tử
    volatile uint32_t LCKR;       // 0x1C – Khóa cấu hình
    volatile uint32_t AFR[2];     // 0x20-0x24 – Chức năng thay thế
} GPIO_TypeDef;

typedef struct {
    volatile uint32_t CR;
    volatile uint32_t PLLCFGR;
    volatile uint32_t CFGR;
    volatile uint32_t CIR;
    volatile uint32_t AHB1RSTR;
    volatile uint32_t AHB2RSTR;
    volatile uint32_t AHB3RSTR;
    uint32_t RESERVED0;
    volatile uint32_t APB1RSTR;
    volatile uint32_t APB2RSTR;
    uint32_t RESERVED1[2];
    volatile uint32_t AHB1ENR;    // 0x30 – Kích hoạt xung nhịp bus AHB1
} RCC_TypeDef;

/* Ánh xạ con trỏ cấu trúc vào bộ nhớ */
#define GPIOA               ((GPIO_TypeDef *) GPIOA_BASE)
#define GPIOE               ((GPIO_TypeDef *) GPIOE_BASE)
#define RCC                 ((RCC_TypeDef *)  RCC_BASE)

/* Hàm trễ vòng lặp NOP chỉ dùng minh họa Debounce (ước lượng, phụ thuộc clock,
 * trình biên dịch, mức tối ưu hóa và mã Assembly; có thể dùng __NOP() của CMSIS Core) */
static void delay_ms(volatile uint32_t ms) {
    while (ms--) {
        for (volatile uint32_t i = 0; i < 3000; i++) {
            __asm("NOP");
        }
    }
}

int main(void) {
    /* BƯỚC 1: Cấp xung nhịp cho GPIOA (Bit 0) trên bus AHB1 */
    RCC->AHB1ENR |= (1UL << 0);

    /* BƯỚC 2: Cấu hình chân PA0 làm Input (Ghi 00 vào MODER[1:0]) */
    GPIOA->MODER &= ~(0x3UL << (0 * 2));

    /* BƯỚC 3: Cấu hình trở kéo Pull-down cho PA0 (Ghi 10 vào PUPDR[1:0])
     * Vì nút WK_UP kết nối Active-High: cần giữ 0V khi thả */
    GPIOA->PUPDR &= ~(0x3UL << (0 * 2));
    GPIOA->PUPDR |=  (0x2UL << (0 * 2));

    /* BƯỚC 4: Đặt mức HIGH trước để LED Active-Low ở trạng thái tắt */
    GPIOA->BSRR = (1UL << 6);

    /* Cấu hình PA6 làm Output Push-Pull (LED1 Onboard) */
    GPIOA->MODER &= ~(0x3UL << (6 * 2));
    GPIOA->MODER |=  (0x1UL << (6 * 2));   // MODER[13:12] = 01 (Output)

    GPIOA->OTYPER &= ~(1UL << 6);          // Push-Pull
    GPIOA->OSPEEDR &= ~(0x3UL << (6 * 2)); // Low speed
    GPIOA->PUPDR &= ~(0x3UL << (6 * 2));   // No pull

    /* BƯỚC 5: Vòng lặp quét trạng thái nút bấm và chống dội */
    while (1) {
        /* Đọc trạng thái chân PA0 qua thanh ghi IDR */
        if ((GPIOA->IDR & (1UL << 0)) != 0) {
            /* Phát hiện mức HIGH lần 1: Nút WK_UP có thể vừa được nhấn */
            delay_ms(20); // Chờ 20 ms vượt qua vùng dội xung cơ khí

            /* Kiểm tra lại lần 2 để xác thực */
            if ((GPIOA->IDR & (1UL << 0)) != 0) {
                /* Nút nhấn hợp lệ: Bật sáng LED1 (kéo PA6 về mức 0V) */
                GPIOA->BSRR = (1UL << (6 + 16));

                /* Chờ nút được nhả */
                while ((GPIOA->IDR & (1UL << 0)) != 0) {
                    /* Giữ LED sáng trong suốt thời gian nhấn giữ */
                }

                /* Xác nhận trạng thái nhả ổn định */
                delay_ms(20);
                if ((GPIOA->IDR & (1UL << 0)) == 0) {
                    GPIOA->BSRR = (1UL << 6); // Đưa PA6 lên 3.3V (LED1 TẮT)
                }
            }
        }
    }

    return 0;
}
```

> [!NOTE] **Phân biệt Bare-metal tự ánh xạ thanh ghi và CMSIS-Device**
> Chương trình trên tự định nghĩa địa chỉ nền, `GPIO_TypeDef`, `RCC_TypeDef` và con trỏ truy cập thanh ghi nên thuộc phương pháp **Bare-metal tự ánh xạ thanh ghi**. Khi lập trình bằng **CMSIS-Device** (`stm32f407xx.h`), các cấu trúc và định nghĩa thanh ghi này đã được chuẩn hóa sẵn, sinh viên có thể đối chiếu lại với `Lab2` và Chương 02.
>
> Ngoài ra, hàm `delay_ms()` dùng vòng lặp `NOP` chỉ phục vụ minh họa Debounce (thời gian trễ ước lượng, phụ thuộc tần số CPU, trình biên dịch, mức tối ưu hóa và cách sinh mã Assembly), không phải bộ định thời chính xác. Với trình biên dịch Keil/CMSIS Core, có thể dùng `__NOP()`.

### 4.2 Giải thích cơ chế thanh ghi IDR và kỹ thuật cô lập bit

Thanh ghi `IDR` là thanh ghi chỉ đọc (Read-only) 32-bit, trong đó 16 bit thấp phản ánh tức thời mức điện thế logic tại 16 chân tương ứng của cổng GPIO. Để trích xuất chính xác trạng thái của chân số $n$, áp dụng phép toán AND theo bit với mặt nạ `(1UL << n)`:

$$\text{Bit State} = (\text{GPIOx}\rightarrow\text{IDR}) \ \& \ (1\text{UL} \ll n)$$

| Nút bấm | Trạng thái vật lý | Điện áp tại chân | Giá trị `IDR` tại bit tương ứng | Biểu thức kiểm tra hợp lệ |
|:---|:---|:---:|:---:|:---|
| **WK_UP (PA0)** | **Thả nút** | $0\text{ V}$ (qua Pull-down) | `Bit 0 = 0` | `(GPIOA->IDR & (1 << 0)) == 0` |
| *(Active-High)* | **Nhấn nút** | $3.3\text{ V}$ (nối nguồn) | `Bit 0 = 1` | `(GPIOA->IDR & (1 << 0)) != 0` |
| **K1 (PE3)** | **Thả nút** | $3.3\text{ V}$ (qua Pull-up) | `Bit 3 = 1` | `(GPIOE->IDR & (1 << 3)) != 0` |
| *(Active-Low)* | **Nhấn nút** | $0\text{ V}$ (nối GND) | `Bit 3 = 0` | `(GPIOE->IDR & (1 << 3)) == 0` |

---

## 5. PHẦN 2: STM32CUBE HAL — LẬP TRÌNH ỨNG DỤNG THỰC TẾ

### 5.1 Cấu hình CubeMX cho bài toán đa nút nhấn và đa LED

| Cổng / Chân | Thiết lập Pinout | Tham số GPIO Settings | Ý nghĩa chức năng |
|:---|:---|:---|:---|
| **PA0** | `GPIO_Input` | Pull-down, Label: `BTN_WKUP` | Nút nhấn WK_UP (Active-High) |
| **PE3** | `GPIO_Input` | Pull-up, Label: `BTN_K1` | Nút nhấn K1 (Active-Low) |
| **PE4** | `GPIO_Input` | Pull-up, Label: `BTN_K0` | Nút nhấn K0 (Active-Low) |
| **PA6** | `GPIO_Output` | Output Push-Pull, Low Speed, Pull: None | LED1 (D1) Onboard (Active-Low) |
| **PA7** | `GPIO_Output` | Output Push-Pull, Low Speed, Pull: None | LED2 (D3) Onboard (Active-Low) |

### 5.2 Mã nguồn HAL — Điều khiển phối hợp 3 nút nhấn

> [!NOTE] **Khác biệt hành vi điều khiển giữa Phần 1 (Bare-metal) và Phần 2 (HAL)**
> - **Phần 1 (Bare-metal):** LED1 (`PA6`) sáng trong thời gian nút `WK_UP` được nhấn giữ và tắt sau khi xác nhận nhả nút ổn định.
> - **Phần 2 (HAL):** Các nút đóng vai trò lệnh điều khiển trạng thái lưu: `WK_UP` (`PA0`) bật LED1, `K0` (`PE4`) bật LED2, `K1` (`PE3`) tắt cả hai LED.
> - Đoạn mã dưới đây trích từ dự án CubeMX; hàm `SystemClock_Config()` do CubeMX sinh ra và đặt trong cùng dự án (không phải mã nguồn độc lập hoàn chỉnh nếu tách rời khỏi dự án CubeMX).

```c
/* ==============================================================================
 * BÀI THỰC HÀNH LAB3B – PHẦN 2: STM32CUBE HAL (TRÍCH DỰ ÁN CUBEMX)
 * Hệ thống: 3 Nút nhấn (WK_UP PA0, K1 PE3, K0 PE4)
 * Chỉ thị: 2 LED Onboard (LED1 PA6, LED2 PA7)
 * ============================================================================== */

#include "main.h"

void SystemClock_Config(void);
static void MX_GPIO_Init(void);

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();

    while (1) {
        /* ======================================================================
         * CHỨC NĂNG 1: Nút WK_UP (PA0 - Active-HIGH) -> Bật LED1 (PA6)
         * ====================================================================== */
        if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
            HAL_Delay(20); // Chờ qua vùng dội (chọn theo kết quả đo thực tế)
            if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) {
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6, GPIO_PIN_RESET); /* Bật LED1 */
                while (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) == GPIO_PIN_SET) { } /* Chờ nhả nút (Blocking) */

                /* Chờ và xác nhận nhả ổn định */
                HAL_Delay(20);
                if (HAL_GPIO_ReadPin(GPIOA, GPIO_PIN_0) != GPIO_PIN_RESET) {
                    /* Chưa xác nhận được trạng thái nhả */
                    continue;
                }
            }
        }

        /* ======================================================================
         * CHỨC NĂNG 2: Nút K0 (PE4 - Active-LOW) -> Bật LED2 (PA7)
         * ====================================================================== */
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
            HAL_Delay(20);
            if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) {
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_7, GPIO_PIN_RESET); /* Bật LED2 */
                while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) == GPIO_PIN_RESET) { }

                /* Chờ và xác nhận nhả ổn định */
                HAL_Delay(20);
                if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_4) != GPIO_PIN_SET) {
                    continue;
                }
            }
        }

        /* ======================================================================
         * CHỨC NĂNG 3: Nút K1 (PE3 - Active-LOW) -> Tắt cả hai LED
         * ====================================================================== */
        if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
            HAL_Delay(20);
            if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) {
                HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET); /* Tắt cả 2 LED */
                while (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) == GPIO_PIN_RESET) { }

                /* Chờ và xác nhận nhả ổn định */
                HAL_Delay(20);
                if (HAL_GPIO_ReadPin(GPIOE, GPIO_PIN_3) != GPIO_PIN_SET) {
                    continue;
                }
            }
        }

        HAL_Delay(10); // Chu kỳ quét lặp
    }
}

static void MX_GPIO_Init(void) {
    GPIO_InitTypeDef GPIO_InitStruct = {0};

    /* Kích hoạt xung nhịp bus AHB1 cho GPIOA và GPIOE */
    __HAL_RCC_GPIOA_CLK_ENABLE();
    __HAL_RCC_GPIOE_CLK_ENABLE();

    /* Khởi tạo mức ngõ ra ban đầu: TẮT cả 2 LED Onboard (mức HIGH 3.3V) */
    HAL_GPIO_WritePin(GPIOA, GPIO_PIN_6 | GPIO_PIN_7, GPIO_PIN_SET);

    /* 1. Cấu hình chân PA0 làm Input Pull-down (Nút WK_UP - Active-HIGH) */
    GPIO_InitStruct.Pin  = GPIO_PIN_0;
    GPIO_InitStruct.Mode = GPIO_MODE_INPUT;
    GPIO_InitStruct.Pull = GPIO_PULLDOWN;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);

    /* 2. Cấu hình chân PE3 (K1) và PE4 (K0) làm Input Pull-up (Active-LOW) */
    GPIO_InitStruct.Pin  = GPIO_PIN_3 | GPIO_PIN_4;
    GPIO_InitStruct.Mode = GPIO_MODE_INPUT;
    GPIO_InitStruct.Pull = GPIO_PULLUP;
    HAL_GPIO_Init(GPIOE, &GPIO_InitStruct);

    /* 3. Cấu hình chân PA6 và PA7 làm Output Push-Pull (LED Onboard) */
    GPIO_InitStruct.Pin   = GPIO_PIN_6 | GPIO_PIN_7;
    GPIO_InitStruct.Mode  = GPIO_MODE_OUTPUT_PP;
    GPIO_InitStruct.Pull  = GPIO_NOPULL;
    GPIO_InitStruct.Speed = GPIO_SPEED_FREQ_LOW;
    HAL_GPIO_Init(GPIOA, &GPIO_InitStruct);
}
```

> [!WARNING] **Giới hạn của phương pháp quét nút tuần tự có chặn (Blocking)**
> Đây là phương pháp quét nút nhấn tuần tự có chặn. Khi một nút đang được giữ, CPU phải chờ nút nhả trong vòng `while` trước khi tiếp tục kiểm tra các nút khác. Vì vậy, phương pháp này chỉ phù hợp với bài toán đơn giản, chưa đáp ứng yêu cầu xử lý đồng thời nhiều sự kiện. Ở `Lab4b`, sinh viên sẽ chuyển sang kỹ thuật xử lý không chặn bằng Soft Timer.

---

## 6. ĐO KIỂM THỰC TẾ VÀ ĐÁNH GIÁ KẾT QUẢ

### 6.1 Giám sát thanh ghi IDR qua Keil C Watch Window

Trong phiên gỡ lỗi Keil MDK (`Ctrl + F5`), mở cửa sổ **`View → Watch Windows → Watch 1`** và nhập các biểu thức sau:

| Biểu thức giám sát | Khi thả nút | Khi nhấn nút | Phân tích trạng thái logic |
|:---|:---:|:---:|:---|
| `*(volatile unsigned int*)0x40020010` *(GPIOA->IDR)* | `Bit 0 = 0` | `Bit 0 = 1` | Nút `WK_UP` (`PA0`, bit 0): Mức `0 V` khi thả, `3.3 V` khi nhấn *(chỉ quan sát bit 0 vì các bit khác phụ thuộc chân còn lại)* |
| `*(volatile unsigned int*)0x40021010` *(GPIOE->IDR)* | `Bit 3 = 1`, `Bit 4 = 1` | `Bit 3 = 0` (`K1`), `Bit 4 = 0` (`K0`) | Nút `K1` (`PE3`, bit 3) và `K0` (`PE4`, bit 4): Mức `3.3 V` khi thả, `0 V` khi nhấn |
| `*(volatile unsigned int*)0x40020014` *(GPIOA->ODR)* | `Bit 6 = 1` *(LED1 tắt)* | `Bit 6 = 0` *(LED1 sáng)* | Mức điện áp ngõ ra điều khiển LED1 (`PA6`, bit 6, Active-Low) |

### 6.2 Đo kiểm hiện tượng dội phím trên Oscilloscope

Kẹp que đo CH1 vào chân **PA0 (Pin 23)** và kẹp mass vào chân **GND**. Thiết lập Oscilloscope:
- **Trigger:** Single Shot, sườn lên (Rising Edge) tại ngưỡng điện áp $1.5\text{ V}$.
- **Timebase:** $5\text{ ms/div}$ hoặc $10\text{ ms/div}$ (để quan sát cửa sổ thời gian từ $50\text{ ms}$ đến $100\text{ ms}$).
- **Volt/div:** $1.0\text{ V/div}$.

```text
            DẠNG SÓNG MINH HỌA TRÊN OSCILLOSCOPE KHI NHẤN NÚT WK_UP (PA0)
   3.3V ───┐   ┌─┐ ┌──┐ ┌────────────────────────────────────── (Ổn định mức HIGH)
           │   │ │ │  │ │
    0V  ───┴───┴─┴─┴──┴─┴──────────────────────────────────────
           ◄── Thời gian dội phím: t_bounce ──►
```

> [!NOTE] **Lưu ý về dữ liệu minh họa**
> Hình dạng tín hiệu trên chỉ minh họa hiện tượng dội phím. Dạng sóng và thời gian dội thực tế cần được sinh viên ghi nhận trực tiếp trên Oscilloscope khi thao tác với nút nhấn của Kit.

**Bảng ghi nhận số liệu dội phím thực tế:**

| Thông số đo kiểm | Lần thử 1 | Lần thử 2 | Lần thử 3 | Giá trị lớn nhất ($t_{\text{bounce,max}}$) |
|:---|:---:|:---:|:---:|:---:|
| Số lượng gai xung rung (Glitches) | `......` | `......` | `......` | `...... xung` |
| Thời gian dội phím ($t_{\text{bounce}}$) | `...... ms` | `...... ms` | `...... ms` | `...... ms` |
| **Thời gian Debounce được lựa chọn ($T_{\text{debounce}}$)** | `...... ms` | `...... ms` | `...... ms` | `...... ms` |
| **Khoảng dự phòng ($T_{\text{debounce}} - t_{\text{bounce,max}}$)** | `...... ms` | `...... ms` | `...... ms` | `...... ms` |

*Kết luận thiết kế:* Khi chọn thời gian lọc, giá trị dội lớn nhất đo được trong các lần thử có ý nghĩa thực tế hơn giá trị trung bình. Cần chọn $T_{\text{debounce}} > t_{\text{bounce,max}}$ kèm **khoảng dự phòng phù hợp** để bảo đảm ổn định khi thao tác liên tục.

---

## 7. BẢNG XỬ LÝ SỰ CỐ THƯỜNG GẶP (TROUBLESHOOTING)

| Hiện tượng sự cố | Nguyên nhân phần cứng / phần mềm | Biện pháp kiểm tra và xử lý |
|:---|:---|:---|
| **1. Nhấn một lần nhưng LED phản hồi nhiều lần** | • Chưa có đoạn mã lọc trễ chống dội phím (Debounce).<br>• Thời gian delay chống dội quá ngắn so với độ rơ cơ khí của nút.<br>• Chỉ chờ trễ mà chưa đọc lại trạng thái để xác nhận. | • Bổ sung hàm trễ `delay_ms(T)` hoặc `HAL_Delay(T)` theo $t_{\text{bounce,max}}$ đo được.<br>• **Bắt buộc đọc lại trạng thái chân GPIO** sau khoảng trễ để xác nhận ở cả pha nhấn và pha nhả. |
| **2. Nút bấm bị đảo ngược logic** (nhả thì LED sáng, nhấn thì LED tắt) | • Nhầm lẫn giữa mức tích cực Active-High (WK_UP) và Active-Low (K0/K1).<br>• Chọn sai cấu hình điện trở kéo nội Pull-up / Pull-down. | • Đối chiếu bảng chân kit: Nút WK_UP (PA0) phải dùng Pull-down (nhấn = SET); nút K0/K1 (PE4/PE3) phải dùng Pull-up (nhấn = RESET). |
| **3. Nhấn nút nhưng LED hoàn toàn không phản hồi** | • Quên cấp xung clock `RCC->AHB1ENR` cho Port A hoặc Port E.<br>• Cấu hình nhầm chân `MODER` thành Analog hoặc Alternate Function.<br>• Quên cấu hình trở kéo làm chân ở trạng thái Floating. | • Kiểm tra lại thanh ghi RCC: Bit 0 (GPIOA) và Bit 4 (GPIOE) phải được bật lên 1.<br>• Đảm bảo `MODER` của chân nút nhấn là `00` (Input) và chân LED là `01` (Output). |
| **4. Xung dội phím trên Oscilloscope quá dài hoặc không ổn định** | • Tiếp điểm nút bấm cơ khí bị oxy hóa hoặc lỏng chân hàn.<br>• Que đo mass tiếp xúc kém với GND của kit. | • Vệ sinh tiếp điểm hoặc chuyển sang thử nghiệm trên nút K1 (PE3) / K0 (PE4).<br>• Kẹp que đo GND trực tiếp vào cọc Header GND của bo mạch. |
| **5. LED sáng hoặc nháy thoáng qua khi khởi động** | • Chưa thiết lập mức `HIGH` cho chân LED Active-Low trước khi chuyển sang Output. | • Kiểm tra trình tự khởi tạo `ODR`/`BSRR` và `MODER`: phải ghi `BSRR` mức `HIGH` trước khi cấu hình `MODER` thành Output. |
| **6. Nhấn một nút nhưng các nút khác không được xử lý** | • Chương trình đang chờ nhả nút trong vòng lặp Blocking (`while`). | • Đây là giới hạn của quét tuần tự có chặn; chuyển sang kỹ thuật không chặn bằng Soft Timer ở `Lab4b`. |

---

## 8. CÂU HỎI KIỂM TRA NHẬN THỨC

1. **Câu 1:** Tại sao nút **WK_UP (PA0)** bắt buộc phải cấu hình điện trở kéo xuống **Pull-down**, trong khi nút **K1 (PE3)** lại bắt buộc phải cấu hình điện trở kéo lên **Pull-up**?
   - *Gợi ý trả lời:* Nút WK_UP trên phần cứng kit được nối một đầu lên nguồn $3.3\text{ V}$. Khi thả nút, chân hở mạch nên cần điện trở Pull-down kéo điện thế về $0\text{ V}$ để tạo mức logic LOW xác định (Active-High). Ngược lại, nút K1 có một đầu nối sẵn xuống GND; khi thả nút cần điện trở Pull-up kéo lên $3.3\text{ V}$ để giữ mức HIGH xác định (Active-Low).
2. **Câu 2:** Khi viết lệnh đọc nút nhấn `if (GPIOA->IDR & (1 << 0))`, tại sao bắt buộc phải sử dụng phép toán `& (1 << 0)` mà không thể so sánh trực tiếp `if (GPIOA->IDR == 1)`?
   - *Gợi ý trả lời:* Thanh ghi `IDR` chứa trạng thái của toàn bộ 16 chân của cổng GPIOA. Nếu so sánh `GPIOA->IDR == 1`, biểu thức chỉ đúng khi chân PA0 ở mức 1 VÀ toàn bộ 15 chân còn lại từ PA1 đến PA15 đều ở mức 0. Phép toán che mặt nạ `& (1 << 0)` giúp cô lập duy nhất trạng thái chân PA0 và loại bỏ hoàn toàn ảnh hưởng của 15 chân còn lại.
3. **Câu 3:** Trình bày ưu điểm và nhược điểm của phương pháp chống dội phím bằng vòng trễ phần mềm (`HAL_Delay(20)`) so với phương pháp chống dội phím bằng mạch lọc phần cứng RC.
   - *Gợi ý trả lời:* Chống dội bằng phần mềm tiết kiệm linh kiện phần cứng và chi phí sản xuất, nhưng nhược điểm là làm khóa chặt CPU (Blocking) trong suốt thời gian trễ $20\text{ ms}$, làm giảm tính thời gian thực của hệ thống (sẽ được khắc phục bằng Soft Timer ở Chương 04 / `Lab4b`). Mạch lọc RC xử lý dội ngay tại tầng vật lý mà không tốn tài nguyên xử lý của CPU.
4. **Câu 4:** Vì sao sau khi phát hiện nút đã nhả, chương trình vẫn cần chờ một khoảng thời gian và đọc lại trạng thái chân GPIO?
   - *Gợi ý trả lời:* Do hiện tượng dội phím cũng xảy ra khi nhả nút. Nếu chỉ kiểm tra một lần rồi thoát vòng chờ, chương trình có thể nhận nhầm trạng thái nhả chưa ổn định. Chờ hết thời gian lọc và đọc lại giúp giảm khả năng nhận sai trạng thái nút.

---

## 9. BÀI TẬP MỞ RỘNG (CHALLENGES)

1. **Thử thách 1 (Nút nhấn đảo trạng thái - Toggle Mode):**
   - Viết chương trình điều khiển: Mỗi lần nhấn nút **WK_UP (PA0)** một lần thì **LED1 (PA6)** đổi trạng thái (đang sáng thành tắt, đang tắt thành sáng).
   - *Yêu cầu:* Mỗi lần nhấn chỉ tạo đúng một sự kiện; giữ nút không được làm LED đổi trạng thái liên tục; phải xác nhận ổn định ở cả pha nhấn và pha nhả.
2. **Thử thách 2 (Điều khiển đa tác vụ 3 nút – 2 LED — Bài tập vận dụng sau khi hoàn thành `Lab4b`):**
   - Sử dụng **Soft Timer** (không dùng `HAL_Delay()` hay vòng lặp chờ nút nhấn) để điều khiển độc lập hai LED:
     - Nhấn **WK_UP (PA0)**: LED1 nhấp nháy tần số $2\text{ Hz}$ (chu kỳ $500\text{ ms}$, mỗi trạng thái kéo dài $250\text{ ms}$).
     - Nhấn **K0 (PE4)**: LED2 (D3, `PA7`) nhấp nháy tần số $5\text{ Hz}$ (chu kỳ $200\text{ ms}$, mỗi trạng thái kéo dài $100\text{ ms}$).
     - Nhấn **K1 (PE3)**: Tắt toàn bộ cả 2 LED và đưa hệ thống về trạng thái chờ.
   - *Lưu ý:* Với LED Active-Low, thời gian chân ở mức `LOW` chính là thời gian LED sáng.

---

> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 4)**
> [← Lab3a](Lab3a%20-%20Dieu%20khien%20LED%20bang%20GPIO%20Output.md) | [📖 Lý thuyết Chương 03](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2003%20%28Mới%29%20-%20Cổng%20vào%20ra%20đa%20năng%20GPIO%20và%20Điều%20khiển%20cơ%20bản.md) | [Bài tiếp: Lab4a →](Lab4a%20-%20Tao%20tre%20va%20dinh%20thoi%20bang%20SysTick.md)

---
**Thẻ liên kết chủ đề**: #lab #thuc_hanh #gpio #input #button #debounce #oscilloscope #stm32f407vet6 #f4ve #hal #bare_metal

