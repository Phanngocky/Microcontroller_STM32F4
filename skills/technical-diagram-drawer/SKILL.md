---
name: technical-diagram-drawer
description: >-
  Vẽ sơ đồ kỹ thuật, sơ đồ khối kiến trúc, giản đồ định thời/dạng sóng và bảng so sánh chất lượng xuất bản (2x supersampled Pillow PNG, 1560 px) theo đúng chuẩn cỡ chữ lớn ngang văn bản, dây nối vuông góc 90 độ, bảng màu ngữ nghĩa thống nhất và quy trình kiểm duyệt trực quan bắt buộc. Kích hoạt skill này bất cứ khi nào người dùng yêu cầu vẽ mới, vẽ lại, phóng to chữ hoặc chỉnh sửa hình minh họa cho giáo trình, bài lab, báo cáo kỹ thuật hoặc slide bài giảng.
---

# Technical Diagram Drawer — Quy chuẩn Vẽ Hình Kỹ thuật 2x Pillow

Skill này đóng gói toàn bộ tiêu chuẩn đồ họa, thư viện vẽ 2x supersampling ([`scripts/fig_kit.py`](./scripts/fig_kit.py)), công cụ kiểm tra tự động ([`scripts/verify_diagram.py`](./scripts/verify_diagram.py)) và mẫu chuẩn ([`examples/sample_block_diagram.py`](./examples/sample_block_diagram.py)) để tạo hình minh họa sắc nét cho giáo trình, bài thực hành và slide bài giảng.

---

## 1. Quy chuẩn Kỹ thuật Bắt buộc

### 1.1. Động cơ vẽ & Độ phân giải
- **Bắt buộc dùng Python Pillow (`PIL`)** qua [`scripts/fig_kit.py`](./scripts/fig_kit.py) với hệ số khử răng cưa **`S = 2`** (vẽ ở kích thước 2x rồi thu nhỏ bằng `Image.LANCZOS`, lưu PNG ở `dpi=(200, 200)`).
- **Không dùng Matplotlib** cho sơ đồ khối, sơ đồ mạch, máy trạng thái (FSM), bảng đối chiếu hoặc giản đồ kiến trúc (Matplotlib dễ lệch chữ, mũi tên đâm vào hộp và cỡ chữ nhỏ).
- **Chiều rộng chuẩn:** **`1560 px`** (tương ứng đúng tỷ lệ Retina 2x khi nhúng Markdown với `width="780"`, đồng thời hiển thị sắc nét trên slide 16:9).
- **Chiều cao khuyến nghị:** **`820 – 980 px`** (tỷ lệ ngang gọn, tránh khoảng trắng thừa; chỉ vượt `1000 px` khi sơ đồ thực sự có 3 tầng dọc trở lên).

### 1.2. Thang Cỡ chữ (Bắt buộc lớn ngang chữ văn bản khi hiển thị `width="780"`)
Vì hình `1560 px` được hiển thị ở `width="780"` (tỷ lệ 2:1), cỡ chữ trên canvas phải đạt tối thiểu gấp đôi cỡ chữ màn hình để đọc thoải mái không cần phóng to:

| Thành phần trong hình | Font chuẩn (`C:\Windows\Fonts`) | Cỡ chữ chuẩn (canvas `1560 px`) | Ghi chú |
| :--- | :--- | :---: | :--- |
| **Tiêu đề Banner chính** | `segoeuib.ttf` | **34 – 38 px** | In hoa, căn giữa trên nền Navy |
| **Phụ đề Banner** | `segoeui.ttf` | **22 – 24 px** | Màu xanh sáng (`C_SKY`) |
| **Tiêu đề Card / Khối lớn** | `segoeuib.ttf` | **24 – 27 px** | Đậm, tương phản cao |
| **Nội dung thân / Gạch đầu dòng** | `segoeui.ttf` | **21 – 24 px** | **Không nhỏ hơn 20 px** |
| **Mã nguồn / Tín hiệu / Thanh ghi** | `consolab.ttf` / `consola.ttf` | **20 – 24 px** | Dùng đơn cách cho code, bus, thanh ghi (`GPIOx->MODER`, `i_clk`) |
| **Nhãn trên dây / Dạng sóng** | `segoeuib.ttf` / `consolab.ttf` | **20 – 23 px** | Nằm gọn ngoài đường dây, không đè nét |

- **Ký tự cấm (thiếu glyph trong `segoeuib.ttf`):** Tuyệt đối **KHÔNG** dùng `⇒`, `⇐`, `⇔` (sẽ hiện ô vuông `□`). Luôn thay bằng `→`, `←`, `↔`, `≥`, `≤`, `≠`, `×`, `−`, `·`, `•`.

### 1.3. Quy tắc Bố cục & Đi dây Vuông góc (Orthogonal Wiring)
1. **100% dây nối vuông góc 90° (Manhattan routing):** Chỉ dùng đoạn ngang (`arrow_h`, `dashed_h`) và đoạn dọc (`arrow_v`, `dashed_v`) hoặc đường gấp khúc 90° (`ortho_arrow`). Cấm dây chéo cắt ngang hộp chữ.
2. **Nút chia nhánh tường minh:** Mọi điểm rẽ nhánh (fan-out) phải có chấm nối `c.dot(x, y, 6.5, color)`.
3. **Khoảng thở chuẩn:** Lề trong thẻ tối thiểu `16–22 px`; khe giữa các thẻ tối thiểu `24–36 px`; khoảng cách giữa đường mũi tên và chữ nhãn tối thiểu `10–14 px`.
4. **Khung thống nhất:** Mọi hình bắt đầu bằng `c.banner(title, subtitle)` (nền Navy `#0F2B46` + thanh nhấn Teal `#0E7490` + viền ngoài `C_FRAME`).

### 1.4. Bảng màu Ngữ nghĩa Thống nhất (có sẵn trong `fig_kit.py`)
- **Navy / Slate (`C_NAVY`, `C_SLATE_*`):** Khung tổng, banner, khối nền trung tính.
- **Blue (`C_BLUE_*`):** Đường dữ liệu chính, Flip-Flop, tầng đồng bộ, điều kiện Setup.
- **Teal (`C_TEAL_*`):** Ngõ ra sạch, miền clock đích, tổng hợp RTL chuẩn.
- **Green (`C_GREEN_*`):** Mẫu thiết kế đúng / PASS / Clock Enable / giải pháp tối ưu.
- **Amber / Orange (`C_AMBER_*`, `C_ORANGE_*`):** Mạch tổ hợp, tín hiệu điều khiển, miền clock nguồn, lưu ý đánh đổi.
- **Red (`C_RED_*`):** Phản mẫu (anti-pattern), lỗi Hold, cảnh báo CDC, nguy cơ Metastability.
- **Purple (`C_PURPLE_*`):** Cây xung nhịp (Clock Tree), nâng cấp SystemVerilog, chú thích chuyên sâu.

### 1.5. Văn phong Học thuật & Từ cấm (Tuyệt đối không vi phạm)
- Mọi chữ trong hình phải ngắn gọn, chuẩn kỹ thuật, không dùng đại từ/cụm từ cấm:
  `chúng ta`, `bạn`, `sinh viên`, `chúng tôi`, `cạm bẫy`, `bẫy`, `mẹo`, `soi`, `hãy nhớ`, `hãy hình dung`, `ống nước`, `vòi cứng`, `bồn chứa`, `ruột`, `xưởng lắp ráp`, `kho thanh ghi`, `quy tắc vàng`, `then chốt`, `triệt tiêu hoàn toàn`.
- Tên tín hiệu, thanh ghi, chân ngoại vi, độ rộng bit (ví dụ `i_host_cmd[11:0]`, `GPIOA->MODER[31:0]`), công thức và thông số định thời trên hình phải **khớp 100%** với mã nguồn (RTL / Embedded C / Reference Manual) và văn bản lý thuyết đi kèm.

---

## 2. Quy trình Thực thi 5 Bước (Bắt buộc)

1. **Lập lưới tọa độ trước khi viết mã:**
   - Chọn kích thước canvas `1560 × H` (ví dụ `1560 × 920`).
   - Chia rõ tọa độ `[x1, y1, x2, y2]` từng thẻ và kiểm tra độ dài dòng văn bản (có thể dùng `c.text_size(txt, font)` để chắc chắn không tràn viền).
2. **Viết kịch bản vẽ dùng `fig_kit.py`:**
   - Thêm thư mục `scripts/` của skill vào `sys.path` rồi `from fig_kit import *`.
   - Tham khảo bố cục mẫu tại [`examples/sample_block_diagram.py`](./examples/sample_block_diagram.py).
   - Lưu kịch bản tạm vào thư mục `scratch/` (không để script rác vào thư mục dự án trừ khi người dùng yêu cầu).
3. **Chạy kịch bản sinh ảnh PNG và chạy kiểm định tự động:**
   Thay `<SKILL_DIR>` bằng thư mục chứa tệp `SKILL.md` đang kích hoạt (ví dụ `C:\Users\ngock\.gemini\config\skills\technical-diagram-drawer` cho toàn máy hoặc `<workspace>\.agents\skills\technical-diagram-drawer` cho riêng dự án):
   ```powershell
   python "<path_to_draw_script.py>"
   python "<SKILL_DIR>\scripts\verify_diagram.py" "<path_to_draw_script.py>" "<path_to_output.png>"
   ```
   Kiểm tra đảm bảo: kích thước ngang `>= 1560 px`, không có ký tự cấm/thiếu glyph, không có từ cấm.
4. **Kiểm duyệt trực quan bằng `read_file` (BẮT BUỘC 100%):**
   - Gọi `read_file` trực tiếp lên từng tệp `.png` vừa tạo.
   - Rà soát 5 tiêu chí bằng mắt:
     1. Chữ có đủ lớn ngang chữ văn bản khi thu về nửa kích thước không?
     2. Có dòng nào bị cắt mép, tràn khỏi thẻ hoặc hiện ô vuông `□` không?
     3. Dây nối có vuông góc 90°, không đâm xuyên chữ hay đè lên nhãn không?
     4. Bố cục có cân đối, không thừa khoảng trắng lớn hay chật chội không?
     5. Tên cổng, độ rộng bit và kiến thức kỹ thuật có khớp 100% với tài liệu không?
   - Nếu có bất kỳ lỗi nào → chỉnh tọa độ/cỡ chữ, vẽ lại và mở `read_file` kiểm tra lại cho đến khi đạt chuẩn.
5. **Nhúng vào tài liệu & Đồng bộ Slide (nếu có):**
   - Nhúng vào Markdown chuẩn:
     ```html
     <p align="center"><img src="../assets/chXX/figXX_YY_ten_hinh.png" alt="Mô tả ngắn gọn chuẩn kỹ thuật" width="780"/></p>
     <p align="center"><em>Hình X.Y: Chú thích hình đầy đủ và khớp nội dung.</em></p>
     ```
   - Nếu hình cũng xuất hiện trong bộ slide `.pptx` / `.md`, tái xuất slide tương ứng để ảnh mới được nhúng đồng bộ.
