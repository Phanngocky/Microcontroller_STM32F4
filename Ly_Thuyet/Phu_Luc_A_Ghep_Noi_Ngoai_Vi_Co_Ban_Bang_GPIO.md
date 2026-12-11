> **TÀI LIỆU MỞ RỘNG — HỌC PHẦN GHÉP NỐI NGOẠI VI STM32F407**
> [← Quay lại Chương 4: GPIO cơ bản](Chuong_04_Cong_Vao_Ra_Da_Nang_GPIO_Va_Dieu_Khien_Co_Ban.md) | [🏠 Mục lục Giáo trình](../Thuc_Hanh/README.md)

---

# Phụ lục mở rộng: Ghép nối ngoại vi cơ bản bằng GPIO (Ma trận phím 4×4, LED 7 thanh, LCD 16×2)

> [!NOTE]
> **Phạm vi tài liệu:**
> Tài liệu này được tách từ Chương 4 (Học phần Vi điều khiển cơ bản) để phục vụ học phần **Ghép nối ngoại vi**. Nội dung trình bày 3 kỹ thuật ghép nối ngoại vi song song kinh điển sử dụng GPIO trên Kit STM32F407VET6 (F4VE): quét ma trận phím 4×4, quét hiển thị đa LED 7 thanh (Time-Multiplexing) và giao tiếp màn hình LCD ký tự HD44780 chế độ 4-bit.

> [!WARNING] **Lưu ý phần cứng khi lắp mạch mở rộng ngoài Kit F4VE:**
> - Các chân `PB0–PB7`, `PD0–PD11` dưới đây là ví dụ ghép nối **bên ngoài kit**. Trước khi đấu dây thực tế, cần đối chiếu sơ đồ nguyên lý Kit F4VE để tránh trùng chân đã gắn sẵn linh kiện trên board (ví dụ `PA6/PA7` nối LED, `PA0/PE3/PE4` nối nút nhấn, `PA13/PA14` nối SWD, `PB0/PB1/PB3–PB5` dùng cho W25Q16/Flash hoặc LCD header tùy phiên bản board).
> - Màn hình LCD HD44780 phổ thông thường dùng nguồn **5 V**; cần kiểm tra ngưỡng mức cao `V_IH` (thường `≥ 0,7 × V_DD = 3,5 V` với nguồn 5 V) hoặc dùng chân chịu 5 V (**FT**) kết hợp mạch dịch mức / cấp nguồn 3,3 V tương thích khi giao tiếp với STM32F407.

---

## 1. Kỹ thuật quét ma trận phím bấm (Matrix Keypad 4×4)

Khi cần đọc 16 phím bấm, việc nối từng phím vào một chân GPIO riêng sẽ tiêu tốn tới 16 chân. Ma trận phím 4×4 bố trí 16 phím tại giao điểm của **4 đường hàng (Row 0–3, Output)** và **4 đường cột (Col 0–3, Input Pull-up)**, giảm số chân xuống còn **8 chân** (`4 + 4`).

```
            Col 0      Col 1      Col 2      Col 3
           (Input)    (Input)    (Input)    (Input)
              │          │          │          │
Row 0 (Out) ──┼──[ 1 ]───┼──[ 2 ]───┼──[ 3 ]───┼──[ A ]
              │          │          │          │
Row 1 (Out) ──┼──[ 4 ]───┼──[ 5 ]───┼──[ 6 ]───┼──[ B ]
              │          │          │          │
Row 2 (Out) ──┼──[ 7 ]───┼──[ 8 ]───┼──[ 9 ]───┼──[ C ]
              │          │          │          │
Row 3 (Out) ──┼──[ * ]───┼──[ 0 ]───┼──[ # ]───┼──[ D ]
```

**Nguyên lý quét hàng – đọc cột:**
1. Cấu hình 4 chân Hàng làm Output Push-Pull, mặc định kéo lên mức HIGH (`3,3 V`).
2. Cấu hình 4 chân Cột làm Input có trở kéo lên nội (`GPIO_PULLUP`). Khi không nhấn phím, cả 4 cột đọc được mức HIGH.
3. Lần lượt kéo từng hàng xuống LOW (`0 V`), các hàng còn lại giữ HIGH. Nếu phím tại giao điểm `(row, col)` đang nhấn, cột `col` sẽ bị kéo xuống LOW.

```c
const char Keypad_Map[4][4] = {
    {'1', '2', '3', 'A'},
    {'4', '5', '6', 'B'},
    {'7', '8', '9', 'C'},
    {'*', '0', '#', 'D'}
};

char Keypad_Scan(void) {
    for (uint8_t row = 0; row < 4; row++) {
        HAL_GPIO_WritePin(GPIOB, GPIO_PIN_0 | GPIO_PIN_1 | GPIO_PIN_2 | GPIO_PIN_3, GPIO_PIN_SET);
        HAL_GPIO_WritePin(GPIOB, (uint16_t)(1U << row), GPIO_PIN_RESET);

        for (uint8_t col = 0; col < 4; col++) {
            uint16_t col_pin = (uint16_t)(1U << (col + 4));
            if (HAL_GPIO_ReadPin(GPIOB, col_pin) == GPIO_PIN_RESET) {
                HAL_Delay(20);
                if (HAL_GPIO_ReadPin(GPIOB, col_pin) == GPIO_PIN_RESET) {
                    while (HAL_GPIO_ReadPin(GPIOB, col_pin) == GPIO_PIN_RESET) { } /* Blocking */
                    return Keypad_Map[row][col];
                }
            }
        }
    }
    return 0;
}
```

> [!NOTE] **Lưu ý kỹ thuật:**
> - **Tính chất chặn (Blocking):** Vòng `while (...)` chờ nhả phím giữ cứng CPU suốt lúc giữ nút; hệ thống đa nhiệm cần chuyển sang máy trạng thái phi khóa kết hợp `HAL_GetTick()`.
> - **Hiện tượng phím ma (Ghosting):** Khi nhấn đồng thời từ 3 phím tạo 3 góc hình chữ nhật trên ma trận không có diode nối tiếp từng phím, dòng điện đi vòng có thể làm xuất hiện tín hiệu phím giả ở góc thứ tư.

---

## 2. Kỹ thuật quét hiển thị đa LED 7 thanh (Time-Multiplexing)

Để điều khiển 4 LED 7 thanh mà không tốn 32 chân GPIO, ta dùng kỹ thuật quét chia sẻ thời gian:
1. Nối song song 8 đường phân đoạn (`a..g, dp`) của 4 LED vào một bus 8-bit (`PD0–PD7`) **qua 8 điện trở hạn dòng độc lập cho từng đoạn** để bảo vệ LED và giới hạn dòng chân GPIO.
2. Tách 4 chân chọn cực chung (`DIG1–DIG4` trên `PD8–PD11`) điều khiển **thông qua tầng đệm transistor** (chân GPIO không đủ dòng kéo trực tiếp cả 8 đoạn LED cùng sáng).
3. Lần lượt tắt chữ số cũ, nạp mã đoạn mới rồi bật chữ số kế tiếp với tần số quét toàn cụm đủ nhanh (tham khảo từ khoảng `50 Hz – 100 Hz` trở lên tùy độ sáng và số chữ số) để tận dụng hiệu ứng lưu ảnh của mắt người.

```
STM32F4 GPIO (Ghép nối mở rộng ngoài kit)
Port D [7:0]  ══[8 × R hạn dòng]══ Bus 8 đoạn (a..g, dp) nối song song ════════╗
                                                                               ║
Port D [11:8] ──[Transistor đệm]── DIG1 ── DIG2 ── DIG3 ── DIG4                ║
                                     │       │       │       │                 ║
                                   ┌───┐   ┌───┐   ┌───┐   ┌───┐               ║
                                   │ 1 │   │ 2 │   │ 3 │   │ 4 │ ◄── [4 LED] ══╝
                                   └───┘   └───┘   └───┘   └───┘
```

```c
/* Mã hex hiển thị 0–9 cho LED 7 đoạn Anode chung (mức 0 = sáng đoạn;
 * quy ước bit: 0=a, 1=b, 2=c, 3=d, 4=e, 5=f, 6=g, 7=dp; thay đổi theo mạch thực tế) */
const uint8_t LED7_HexCode[10] = {
    0xC0, 0xF9, 0xA4, 0xB0, 0x99,   /* 0, 1, 2, 3, 4 */
    0x92, 0x82, 0xF8, 0x80, 0x90    /* 5, 6, 7, 8, 9 */
};
```

---

## 3. Giao tiếp màn hình LCD ký tự HD44780 (Chế độ 4-bit)

Chế độ 4-bit chỉ dùng 6 chân GPIO (`RS`, `E`, `D4–D7`, chân `RW` nối GND cố định chế độ Ghi). Mỗi byte dữ liệu hoặc lệnh được chia làm 2 nửa 4-bit (High Nibble trước, Low Nibble sau) và chốt bằng xung trên chân `E`.

```c
static void LCD_Write_Nibble(uint8_t nibble) {
    HAL_GPIO_WritePin(LCD_PORT, LCD_D4_PIN, (nibble & 0x01U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(LCD_PORT, LCD_D5_PIN, (nibble & 0x02U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(LCD_PORT, LCD_D6_PIN, (nibble & 0x04U) ? GPIO_PIN_SET : GPIO_PIN_RESET);
    HAL_GPIO_WritePin(LCD_PORT, LCD_D7_PIN, (nibble & 0x08U) ? GPIO_PIN_SET : GPIO_PIN_RESET);

    HAL_GPIO_WritePin(LCD_PORT, LCD_E_PIN, GPIO_PIN_SET);
    HAL_Delay(1);
    HAL_GPIO_WritePin(LCD_PORT, LCD_E_PIN, GPIO_PIN_RESET);
    HAL_Delay(1);
}

void LCD_Send_Cmd(uint8_t cmd) {
    HAL_GPIO_WritePin(LCD_PORT, LCD_RS_PIN, GPIO_PIN_RESET);
    LCD_Write_Nibble(cmd >> 4);
    LCD_Write_Nibble(cmd & 0x0FU);
    if (cmd == 0x01U || cmd == 0x02U) { HAL_Delay(2); }
}

void LCD_Send_Char(char data) {
    HAL_GPIO_WritePin(LCD_PORT, LCD_RS_PIN, GPIO_PIN_SET);
    LCD_Write_Nibble((uint8_t)data >> 4);
    LCD_Write_Nibble((uint8_t)data & 0x0FU);
}

void LCD_Init(void) {
    HAL_Delay(50);                               /* Chờ nguồn LCD ổn định (> 40 ms) */
    /* Chuỗi 0x03 x 3 đưa HD44780 về trạng thái 8-bit xác định trước khi sang 4-bit
     * (bảo đảm đồng bộ kể cả khi MCU reset mềm trong lúc LCD đang dở giữa hai nibble) */
    HAL_GPIO_WritePin(LCD_PORT, LCD_RS_PIN, GPIO_PIN_RESET);
    LCD_Write_Nibble(0x03); HAL_Delay(5);
    LCD_Write_Nibble(0x03); HAL_Delay(1);
    LCD_Write_Nibble(0x03); HAL_Delay(1);
    LCD_Write_Nibble(0x02);                      /* Chuyển chính thức sang giao diện 4-bit */

    LCD_Send_Cmd(0x28);                          /* 4-bit, 2 hàng, font 5x8 */
    LCD_Send_Cmd(0x0C);                          /* Bật hiển thị, tắt con trỏ */
    LCD_Send_Cmd(0x06);                          /* Tự tăng con trỏ sang phải */
    LCD_Send_Cmd(0x01); HAL_Delay(2);            /* Xóa màn hình */
}

void LCD_Print(const char *str) {
    while (*str) { LCD_Send_Char(*str++); }
}
```

> [!NOTE] **Lưu ý về Busy Flag:**
> Các lệnh `HAL_Delay()` ở trên là cách chờ cố định đơn giản khi chân `RW` nối cứng xuống GND. Nếu phần cứng nối chân `RW` vào GPIO và hỗ trợ đổi hướng chân dữ liệu, phần mềm có thể đọc cờ bận (**Busy Flag** tại bit `D7`) của HD44780 để tối ưu thời gian thực thi.

---

**Thẻ liên kết chủ đề**: #stm32f4 #ghep_noi_ngoai_vi #gpio #keypad #led7seg #lcd_hd44780
