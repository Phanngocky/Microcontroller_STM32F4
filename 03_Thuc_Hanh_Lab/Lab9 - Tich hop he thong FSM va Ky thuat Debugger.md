> [!NAV] **HỆ THỐNG BÀI THỰC HÀNH STM32F407 (BUỔI 12)**
> [📖 Lý thuyết Chương 09: Tích hợp & Debugger](../01B_Giao_Trinh_Ly_Thuyet_STM32F4_Hieu_Chinh/Chương%2009%20(Mới)%20-%20Tích%20hợp%20kiến%20thức%20và%20Kỹ%20thuật%20Debugger%20trong%20Lập%20trình%20STM32F4.md) | [[Lab 09A - Input Capture do tan so chu ky va Duty Cycle|← Lab8 / Lab 09A (Input Capture)]] | [[Dashboard - Giáo trình STM32F407|🏠 Dashboard]]

---

# Bài Thực hành Lab9: Tích hợp Hệ thống FSM và Kỹ thuật Debugger (`DBG-01` – `DBG-08`)

> [!NOTE] **Thông tin bài thực hành**
> - **Vị trí trong khung 12 buổi:** **Buổi 12** (`Chương 09` – Tổng kết học phần Cơ sở vi điều khiển STM32F4).
> - **Thời lượng thực hành:** 3 tiết (180 phút — theo khung Buổi 12) trên Kit **STM32F407VET6 (F4VE)**.
> - **Điều kiện tiên quyết:** Hoàn thành các bài thực hành `Lab 00` – `Lab 09A` và học xong **Chương 09 (Mới)**.

> [!ABSTRACT] **Tóm tắt bài Lab:**
> Thực hiện **quy trình kỹ thuật hoàn chỉnh** gồm **2 giai đoạn liên tiếp**:
> - **Giai đoạn 1 (Thiết kế & Triển khai ứng dụng tích hợp):** Xây dựng hệ thống **FSM 3 trạng thái (`STOP`, `RUN_MODE1`, `RUN_MODE2`)** phối hợp GPIO (`PA7` LED D3), EXTI/NVIC (`K0 = PE4`, `K1 = PE3`), Timer định kỳ (`TIM6 = 20 ms`) và PWM (`TIM3_CH1 = PA6`, `1 kHz`, `CC1P = 1`), bảo vệ đoạn găng bằng `PRIMASK` và khởi tạo an toàn sau Reset.
> - **Giai đoạn 2 (Phân tích lỗi bằng Debugger):** Nhận 1–2 bài cài lỗi đại diện từ bộ `DBG-01`–`DBG-08` (nhóm bắt buộc: `DBG-01`, `DBG-02`, `DBG-04`, `DBG-05`, `DBG-08`), áp dụng **quy trình 6 bước dựa trên giả thuyết** để tìm nguyên nhân gốc và nộp **Báo cáo phân tích lỗi Debugger 7 mục có bằng chứng**.

> [!NOTE] **Mục tiêu thực hành**
> Sau khi hoàn thành bài thực hành này, sinh viên có khả năng:
> 1. Thiết kế FSM, phân rã `Process_Events()` → `Update_State()` → `Update_Outputs()` và triển khai hệ thống đa ngoại vi không chặn trên Kit F4VE.
> 2. Áp dụng đúng bảo vệ đoạn găng `PRIMASK`, phân biệt biến `volatile` dùng chung với ISR và biến nội bộ trong `main()`, phân biệt `W1C` (`EXTI->PR`) và `W0C` (`TIM6->SR`).
> 3. Vận dụng Debugger Cấp độ 1 (Breakpoint, Watch, Call Stack) và Cấp độ 2 (`RCC`, `GPIO`, `SYSCFG`, `EXTI`, `NVIC`, `TIM3/6` SFRs) để **giải thích được vì sao hệ thống hoạt động sai dựa trên bằng chứng thanh ghi**, thay vì sửa mò.

---

## 1. YÊU CẦU THIẾT BỊ & QUY ƯỚC CHÂN KIT F4VE

| Chân MCU | Linh kiện Kit F4VE | Cấu hình & Vai trò |
| :-: | :--- | :--- |
| **`PA6`** | LED D1 (Active-Low) | `TIM3_CH1` (`AF2`), PWM `1 kHz`, `CC1P = 1` (`PSC = 83`, `ARR = 999`) |
| **`PA7`** | LED D3 (Active-Low) | GPIO Output (`STOP`: tắt `HIGH`, `RUN`: sáng `LOW`) |
| **`PE4`** | Nút `K0` (Active-Low, Pull-up) | `EXTI4` sườn xuống — chuyển **`RUN ↔ STOP`** |
| **`PE3`** | Nút `K1` (Active-Low, Pull-up) | `EXTI3` sườn xuống — chuyển **`RUN_MODE1 ↔ RUN_MODE2`** |
| **`PA13/14`** | Cổng `SWD` | Kết nối ST-Link V2 — **không cấu hình đè** |

---

## 2. GIAI ĐOẠN 1 — TRIỂN KHAI ỨNG DỤNG FSM TÍCH HỢP

### 2.1 Yêu cầu kỹ thuật bắt buộc
1. **Khởi tạo an toàn sau Reset:** Hệ thống bắt đầu ở `SYS_STOP`, `TIM3->CCR1 = 0`, `PA7 = HIGH`, tuyệt đối không để LED D1/D3 lóe sáng lúc khởi động.
2. **Tách biệt ISR và `main()`:**
   - `EXTI4_IRQHandler()` (`K0`), `EXTI3_IRQHandler()` (`K1`): chỉ kiểm tra và xóa cờ `EXTI->PR` (`W1C`), đặt cờ `g_evt_k0`/`g_evt_k1`.
   - `TIM6_DAC_IRQHandler()` (`PSC = 8399`, `ARR = 199` → `20 ms`): chỉ xóa `TIM6->SR = ~TIM_SR_UIF` (`W0C`) và đặt `g_evt_tim = 1U`.
   - Trong `main()`, dùng `App_FetchEvents()` lưu/khôi phục `PRIMASK` để lấy và xóa cờ nguyên tử, chống dội khóa `200 ms`, ưu tiên `K0` trước `K1`, cập nhật FSM và gọi `Set_PWM_Duty()` (`ARR = 999`, `CCR1 = 0..1000`).
3. **Kiểm chứng:** Quan sát `s_state`, `s_duty`, `TIM3->CCR1` trên *Watch/SFRs* và đo sóng trên `PA6` bằng Oscilloscope (`RUN_MODE1`: `1 kHz`, mức `LOW` rộng `500 µs`).

---

## 3. GIAI ĐOẠN 2 — PHÂN TÍCH LỖI BẰNG DEBUGGER (`DBG-01` – `DBG-08`)

Giảng viên giao **1–2 bài cài lỗi đại diện** thuộc nhóm bắt buộc (`DBG-01`: lỗi GPIO; `DBG-02`: lỗi EXTI/SYSCFG; `DBG-04`: sai `TIMCLK`/thiếu `UG`; `DBG-05`: sai kênh PWM/`AFR`; `DBG-08`: mất cờ sự kiện / xóa sai `TIMx->SR`). **Sinh viên không được sửa mã nguồn trước khi hoàn thành Bước 1–5 của quy trình 6 bước:**

1. Mô tả **Hiện tượng** quan sát trên Kit F4VE.
2. Liệt kê 2–3 **Giả thuyết** gắn với thanh ghi/biến kiểm tra cụ thể.
3. Chọn **Điểm quan sát** (Breakpoint, *Watch*, *SFRs*).
4. Thu thập **Dữ liệu quan sát** (giá trị thực tế vs giá trị mong đợi).
5. Chứng minh **Nguyên nhân gốc** từ dữ liệu.
6. **Sửa lỗi** chính xác dòng mã nguồn.
7. **Kiểm chứng lại** sau khi sửa (ảnh thanh ghi + hành vi FSM / dạng sóng).

---

## 4. TIÊU CHÍ ĐÁNH GIÁ KẾT QUẢ (RUBRIC BUỔI 12)

| Tiêu chí | Mức đạt (100%) | Cần cải thiện (50%) | Chưa đạt (0%) |
|:---|:---|:---|:---|
| **Ứng dụng FSM (Giai đoạn 1)** | Chạy đủ 3 trạng thái, khởi tạo an toàn không lóe, ISR ngắn + `PRIMASK`, đo PWM `1 kHz` đúng | Chạy được LED nhưng còn xử lý trong ISR hoặc thiếu `PRIMASK` | Không chuyển trạng thái hoặc sai PWM |
| **Báo cáo Debugger 7 mục (Giai đoạn 2)** | Đủ 7 mục; ảnh *SFRs/Watch* có chú thích, đối chiếu đúng **mong đợi vs thực tế**, giải thích được nguyên nhân gốc và có minh chứng sau sửa | Sửa được lỗi chạy đúng nhưng thiếu bằng chứng thanh ghi hoặc thiếu giải thích nguyên nhân | Chỉ nộp ảnh chụp hoặc sửa mò không có báo cáo |
| **Vấn đáp tổng kết** | Giải thích rõ đường đi sự kiện, `W1C` vs `W0C`, `TIMCLK` và tác động tối ưu hóa | Trả lời được một phần, còn nhầm thanh ghi | Không giải thích được mã nguồn |
