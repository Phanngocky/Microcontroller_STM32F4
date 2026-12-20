ĐỊNH HƯỚNG CHI TIẾT KHUNG GIÁO TRÌNH VÀ HỆ THỐNG THỰC HÀNH STM32F407

Phạm vi: Hai thư mục `01B\_Giao\_Trinh\_Ly\_Thuyet\_STM32F4\_Hieu\_Chinh` và `03\_Thuc\_Hanh\_Lab`.

Định hướng: 9 chương lý thuyết – 12 buổi thực hành – tổ chức học tập theo hướng tích lũy năng lực và phát triển ứng dụng.

\---

PHẦN I. ĐỊNH HƯỚNG TỔ CHỨC CHUNG

1. Mục tiêu tổ chức lại giáo trình

Việc tổ chức lại giáo trình nhằm tạo ra sự thống nhất giữa ba thành phần:

Lý thuyết: Giúp sinh viên hiểu kiến trúc, nguyên lý hoạt động, cấu trúc phần cứng và cơ chế điều khiển các ngoại vi của STM32F407.

Thực hành: Giúp sinh viên biết cấu hình, lập trình, vận hành và kiểm chứng các chức năng đã học.

Ứng dụng: Giúp sinh viên kết hợp các kiến thức đã học để xây dựng một chương trình điều khiển có cấu trúc, có khả năng mở rộng và có thể kiểm thử.

Các chương và bài thực hành không được xây dựng như những nội dung độc lập. Mỗi buổi học cần tạo ra một kết quả cụ thể, đồng thời cung cấp kiến thức và sản phẩm làm nền tảng cho buổi tiếp theo.

1. Nguyên tắc tổ chức nội dung
   1. Giữ cấu trúc 9 chương

Không tách thêm chương mới. Nội dung hiện có được sắp xếp lại theo thứ tự:

Chương	Nguồn nội dung	Tên chương định hướng

01	Chương 01 mới	Kiến trúc hệ thống, cơ chế khởi động và quản lý hoạt động của STM32F407

02	Chương 03 cũ	Cơ sở ngôn ngữ C trong lập trình Bare-metal

03	Chương 04 cũ	Cổng vào ra GPIO và điều khiển cơ bản

04	Chương 05 cũ	Bộ định thời System Tick Timer – SysTick

05	Chương 06 cũ	Bộ quản lý ngắt NVIC và ngắt ngoại vi EXTI

06	Chương 07 cũ	Bộ định thời Timer cơ bản và đa năng

07	Chương 08 cũ	Output Compare và điều chế độ rộng xung PWM

08	Chương 09 cũ	Input Capture và đo lường tín hiệu

09	Chương 10 cũ	Tích hợp kiến thức và kỹ thuật Debugger trong lập trình STM32F4

1. Phân bổ 12 buổi thực hành

Nhóm kiến thức	Buổi	Trọng tâm

Nền tảng hệ thống và lập trình C	1–2	Môi trường phát triển, project, C nhúng, thanh ghi và CMSIS

GPIO	3–4	Điều khiển chân vào/ra và ứng dụng hiển thị

Cơ sở thời gian và ngắt	5–6	SysTick, NVIC, EXTI

Timer	7–8	Định thời phần cứng, Timer Interrupt và External Counter

Tạo và điều khiển tín hiệu	9–10	Output Compare và PWM

Đo lường tín hiệu	11	Input Capture

Tích hợp hệ thống	12	FSM, Debugger và ứng dụng tổng hợp

1. Phương pháp triển khai trên lớp

Thống nhất sử dụng ba mức tiếp cận:

Mức 1 – HAL và CubeMX:

Là phương pháp triển khai ứng dụng chính.

Sinh viên sử dụng CubeMX để cấu hình ngoại vi và tạo mã khởi tạo.

Sử dụng HAL để lập trình, vận hành và kiểm thử chức năng.

Sử dụng Keil MDK để biên dịch, nạp chương trình và Debugger.

Mức 2 – CMSIS:

Sinh viên tìm hiểu cách cấu hình ngoại vi thông qua các cấu trúc và định nghĩa thanh ghi.

Đối chiếu các hàm HAL với những thao tác thanh ghi tương ứng.

Hiểu được mối liên hệ giữa cấu hình phần mềm và hoạt động phần cứng.

Mức 3 – Bare-metal:

Phân tích địa chỉ cơ sở, Offset và vị trí bit.

Thực hành phép toán bit, con trỏ và truy cập trực tiếp vùng nhớ ngoại vi.

Làm rõ cơ chế hoạt động của thanh ghi trước khi sử dụng các thư viện mức cao.

Không bắt buộc sinh viên viết lại toàn bộ chương trình bằng cả ba phương pháp. Giảng viên lựa chọn các chức năng phù hợp để đối chiếu, giúp sinh viên hiểu bản chất mà không làm tăng khối lượng lập trình không cần thiết.

1. Debugger được sử dụng xuyên suốt

Debugger không chỉ là nội dung của Chương 09. Sinh viên cần được làm quen từ Buổi 1 và tiếp tục sử dụng trong các buổi sau để:

Quan sát biến và vùng nhớ.

Theo dõi trạng thái thanh ghi.

Đặt Breakpoint và thực hiện từng bước.

Kiểm tra quá trình thực thi chương trình.

Phát hiện lỗi cấu hình, lỗi xử lý và lỗi logic.

Buổi 12 tập trung vào kỹ năng Debugger ở mức tích hợp và phân tích lỗi hệ thống.

\---

PHẦN II. ĐỊNH HƯỚNG CHI TIẾT 9 CHƯƠNG LÝ THUYẾT

CHƯƠNG 01. KIẾN TRÚC HỆ THỐNG, CƠ CHẾ KHỞI ĐỘNG VÀ QUẢN LÝ HOẠT ĐỘNG CỦA STM32F407

1\.1. Vai trò của chương

Chương 01 cung cấp nền tảng để sinh viên hiểu STM32F407 hoạt động như một hệ thống vi điều khiển hoàn chỉnh, thay vì chỉ xem đây là một bộ xử lý thực hiện chương trình C.

Sinh viên cần hình dung được:

Cấu trúc lõi ARM Cortex-M4.

Quan hệ giữa CPU, bus và các vùng nhớ.

Cách vi điều khiển khởi động và bắt đầu thực thi chương trình.

Vai trò của hệ thống xung nhịp.

Cơ chế Reset, Exception và quản lý năng lượng.

1\.2. Nội dung định hướng

Mục	Nội dung chính	Yêu cầu triển khai

1\.1	Tổng quan kiến trúc STM32F407	Giới thiệu dòng STM32F4, Cortex-M4, kiến trúc Harvard cải tiến, pipeline, Thumb-2, FPU và DSP

1\.2	Cấu trúc lõi và cơ chế thực thi	PC, LR, SP, MSP, PSP, Thread Mode, Handler Mode, Exception entry/return và Stack Frame

1\.3	Bus và Memory Map	I-Code, D-Code, System Bus, Bus Matrix, AHB/APB, Flash, SRAM, CCM RAM và vùng địa chỉ ngoại vi

1\.4	Quá trình khởi động	Boot Mode, Vector Table, MSP, PC, Reset\_Handler, SystemInit, khởi tạo `.data`, `.bss` và C Runtime

1\.5	Reset và khởi động lại	Power Reset, System Reset, Software Reset, Watchdog và các cờ xác định nguyên nhân Reset

1\.6	Quản lý năng lượng	Run, Sleep, Stop, Standby, WFI, WFE và cơ chế thức dậy

1\.7	Hệ thống xung nhịp RCC	HSI, HSE, LSI, LSE, PLL, Clock Tree, AHB, APB và Timer Clock

1\.8	Cấu hình và kiểm chứng Clock Tree	Cấu hình CubeMX, kiểm tra thông số Clock, đối chiếu thanh ghi và Debugger

1\.9	Tổng kết và bài tập	Bài tập về kiến trúc, khởi động, Reset và xung nhịp

1\.3. Nội dung cần nhấn mạnh

Về kiến trúc và thực thi:

Phân biệt lõi xử lý Cortex-M4 với các thành phần ngoại vi tích hợp trong STM32F407.

Làm rõ vai trò của các thanh ghi lõi và cơ chế sử dụng Stack.

Giải thích quá trình chuyển từ Thread Mode sang Handler Mode khi Exception được chấp nhận.

Giới thiệu cơ chế lưu ngữ cảnh và khôi phục ngữ cảnh.

Về khởi động:

Cần mô tả rõ luồng thực thi từ khi Reset đến khi chương trình C bắt đầu hoạt động:

Xác định chế độ Boot.

Truy cập Vector Table.

Nạp giá trị MSP ban đầu.

Lấy địa chỉ Reset\_Handler.

Thực hiện các bước khởi tạo hệ thống.

Khởi tạo vùng dữ liệu và môi trường C Runtime.

Chuyển đến hàm `main()`.

Cần phân biệt phần xử lý trong Startup Code với phần cấu hình hệ thống thường được thực hiện trong `SystemInit()` hoặc `SystemClock\_Config()`, tùy cấu trúc project và thư viện sử dụng.

Về Clock Tree:

Sử dụng cấu hình chuẩn của kit STM32F407VET6 làm ví dụ xuyên suốt:

Thông số	Giá trị định hướng

HSE	8 MHz

PLLM	4

PLLN	168

PLLP	2

PLLQ	7

SYSCLK	168 MHz

HCLK	168 MHz

PCLK1	42 MHz

PCLK2	84 MHz

Timer APB1	84 MHz

Timer APB2	168 MHz

PLL48CK	48 MHz

Các giá trị trên phải được đối chiếu với cấu hình thực tế của kit, đặc biệt là nguồn HSE, Voltage Scale và Flash Latency.

1\.4. Định hướng thực hành

Buổi 1 sử dụng Chương 01 làm nền tảng để sinh viên làm quen với project và hệ thống phát triển. Không yêu cầu sinh viên phải hoàn thành toàn bộ nội dung chuyên sâu của chương trong buổi đầu.

Nội dung đọc thêm hoặc tự học gồm:

Phân tích Startup Code.

Tìm hiểu Linker Script.

Phân tích Vector Table.

Tìm hiểu các chế độ tiết kiệm năng lượng.

Phân tích chi tiết Memory Map.

\---

CHƯƠNG 02. CƠ SỞ NGÔN NGỮ C TRONG LẬP TRÌNH BARE-METAL

2\.1. Vai trò của chương

Chương này giúp sinh viên có đủ kiến thức C để hiểu cách chương trình tương tác với phần cứng vi điều khiển.

Không tổ chức chương như một giáo trình C tổng quát. Cần ưu tiên những nội dung có liên hệ trực tiếp đến lập trình nhúng và truy cập thanh ghi.

1. Nội dung định hướng

Mục	Nội dung	Kết quả cần đạt

2\.1	Cơ sở ngôn ngữ C	Sử dụng biến, kiểu dữ liệu, toán tử, điều kiện và vòng lặp

1. `	`Kiểu dữ liệu và biểu diễn số	Hiểu nhị phân, thập phân, thập lục phân và kiểu số nguyên
1. `	`Phép toán bit	Biết đặt, xóa, đảo và kiểm tra bit
1. `	`Hàm, mảng và cấu trúc dữ liệu	Tổ chức chương trình theo hàm, mảng và `struct`
1. `	`Con trỏ và địa chỉ	Hiểu địa chỉ biến, con trỏ và truy cập gián tiếp
1. `	`Từ khóa `volatile`	Hiểu sự thay đổi dữ liệu ngoài luồng thực thi thông thường
1. `	`Địa chỉ thanh ghi	Hiểu Base Address, Offset và địa chỉ thanh ghi
1. `	`Ánh xạ thanh ghi bằng cấu trúc	Hiểu cách tổ chức các thanh ghi ngoại vi bằng `struct`
1. `	`CMSIS-Device	Sử dụng định nghĩa thanh ghi và cấu trúc ngoại vi có sẵn
1. Định hướng tổ chức bài tập

Chương hiện có 24 bài tập. Không nhất thiết yêu cầu sinh viên làm đủ 24 bài trên lớp.

Cần phân loại thành:

Bắt buộc: Kiểu dữ liệu, biểu diễn số, phép toán bit, con trỏ, địa chỉ và `volatile`.

Vận dụng: Base Address, Offset, ánh xạ thanh ghi bằng `struct`.

Tự học/mở rộng: Các bài tập C nâng cao không trực tiếp phục vụ 12 buổi thực hành.

Bài tập cần dẫn dắt sinh viên từ thao tác trên biến thông thường đến thao tác trên vùng nhớ và thanh ghi ngoại vi.

1. Liên kết với thực hành

Buổi 2 sử dụng các bài tập C để chuẩn bị cho GPIO:

Viết chương trình đặt và xóa bit.

Xác định địa chỉ một thanh ghi từ Base Address và Offset.

Khai báo con trỏ truy cập một vùng nhớ.

Phân tích ý nghĩa của `volatile`.

So sánh cách truy cập thanh ghi bằng địa chỉ trực tiếp và CMSIS-Device.

\---

CHƯƠNG 03. CỔNG VÀO RA GPIO VÀ ĐIỀU KHIỂN CƠ BẢN

3\.1. Vai trò của chương

GPIO là ngoại vi đầu tiên sinh viên trực tiếp sử dụng để điều khiển kit. Chương này cần làm rõ cả nguyên lý phần cứng và cách lập trình.

Nội dung được tổ chức để phục vụ đúng hai buổi thực hành:

Buổi 3: GPIO Output.

Buổi 4: GPIO Input và ứng dụng hiển thị.

3\.2. Nội dung định hướng

Mục	Nội dung	Yêu cầu

3\.1	Tổng quan GPIO	Vai trò, cấu trúc và khả năng của cổng GPIO

3\.2	Cấu trúc một chân GPIO	Input, Output, Alternate Function và Analog

3\.3	Các thanh ghi GPIO	MODER, OTYPER, OSPEEDR, PUPDR, IDR, ODR, BSRR và AFR

3\.4	GPIO Output	Cấu hình Output, Push-Pull, Open-Drain và điều khiển mức logic

3\.5	GPIO Input	Đọc trạng thái chân, Pull-up, Pull-down và trạng thái đầu vào

3\.6	HAL và CMSIS trong GPIO	Cấu hình và điều khiển GPIO bằng HAL, đối chiếu thanh ghi

3\.7	Ứng dụng GPIO	Nút nhấn, LED, LED 7 đoạn và LCD cơ bản

3\.3. Nội dung thực hành cần đáp ứng

Phần A – GPIO Output:

Cấu hình một chân làm Output.

Điều khiển mức logic 0.

Điều khiển mức logic 1.

Đảo trạng thái chân.

Tạo chu kỳ nhấp nháy LED.

Điều khiển nhiều LED.

Đối chiếu thao tác HAL với CMSIS.

Phần B – GPIO Input:

Đọc trạng thái nút nhấn.

Điều khiển LED theo trạng thái nút.

Sử dụng nhiều nút để điều khiển các trạng thái khác nhau.

Giới thiệu hiện tượng dội phím và phương pháp xử lý cơ bản.

Phần C – Ứng dụng hiển thị:

Tìm hiểu cấu trúc LED 7 đoạn.

Điều khiển một LED 7 đoạn.

Quét nhiều LED 7 đoạn.

Hiển thị số có dấu, ví dụ `-25`.

Sử dụng nút nhấn tăng/giảm giá trị hiển thị.

Tìm hiểu nguyên lý giao tiếp LCD.

Khởi tạo LCD và hiển thị dữ liệu.

Hiển thị trạng thái nút nhấn và LED.

3\.4. Lưu ý biên soạn

Cần phân biệt mức logic tại chân GPIO với trạng thái sáng/tắt của LED.

Ví dụ, LED D1 tại PA6 trên kit F4VE là Active-Low. Vì vậy, mức logic 0 tương ứng LED sáng và mức logic 1 tương ứng LED tắt.

Phần LED 7 đoạn và LCD cần có sơ đồ kết nối đúng với module thực tế. Không tự ý chọn chân GPIO trước khi kiểm tra sơ đồ kit, mạch hiển thị và các chức năng đang sử dụng.

\---

CHƯƠNG 04. BỘ ĐỊNH THỜI SYSTEM TICK TIMER – SYSTICK

4\.1. Vai trò của chương

Giúp sinh viên hiểu cơ chế tạo cơ sở thời gian trong vi điều khiển và phân biệt cách sử dụng SysTick bằng Polling với Interrupt.

4\.2. Nội dung định hướng

Mục	Nội dung

4\.1	Tổng quan SysTick và vai trò trong Cortex-M

4\.2	Cấu trúc và các thanh ghi SysTick

4\.3	Nguyên lý bộ đếm và cơ chế Reload

4\.4	Tính toán chu kỳ SysTick

4\.5	Polling và COUNTFLAG

4\.6	SysTick Interrupt

4\.7	Tạo hàm Delay

4\.8	Non-blocking Soft Timer và ứng dụng

4\.3. Yêu cầu sư phạm

Cần giải thích rõ:

Quan hệ giữa tần số Clock và giá trị Reload.

Cách tính thời gian đếm.

Sự khác nhau giữa Blocking Delay và Non-blocking.

Vai trò của SysTick trong tạo mốc thời gian.

Hạn chế khi sử dụng Delay chặn trong chương trình có nhiều tác vụ.

4\.4. Liên kết thực hành

Lab 05A: Delay chính xác dùng SysTick.

Lab 05B: Non-blocking Soft Timer và đa nhiệm.

Sinh viên cần tiến từ tạo một khoảng trễ đơn giản đến tổ chức nhiều tác vụ có chu kỳ độc lập.

\---

CHƯƠNG 05. BỘ QUẢN LÝ NGẮT NVIC VÀ NGẮT NGOẠI VI EXTI

5\.1. Vai trò của chương

Giúp sinh viên hiểu cơ chế xử lý sự kiện bất đồng bộ và sự phối hợp giữa ngoại vi tạo ngắt, NVIC và CPU.

5\.2. Nội dung định hướng

Mục	Nội dung

5\.1	Tổng quan Exception và Interrupt

5\.2	Kiến trúc NVIC

5\.3	Priority và cơ chế ưu tiên ngắt

5\.4	Quá trình tiếp nhận và xử lý ngắt

5\.5	Cấu trúc EXTI

5\.6	Cấu hình nguồn ngắt ngoài

5\.7	Liên kết GPIO – EXTI – NVIC

5\.8	Xây dựng chương trình xử lý ngắt

5\.3. Nội dung cần nhấn mạnh

Cần làm rõ quá trình:

Tín hiệu thay đổi tại chân GPIO.

EXTI phát hiện điều kiện ngắt.

NVIC tiếp nhận yêu cầu và xét ưu tiên.

CPU chuyển sang xử lý Handler.

Hàm ISR được thực thi.

Chương trình trở về luồng xử lý trước đó.

Cần phân biệt xử lý trực tiếp trong ISR với việc ghi nhận sự kiện và chuyển phần xử lý ứng dụng về `main()`.

5\.4. Liên kết thực hành

Lab 06A tập trung vào:

Chuyển chương trình đọc nút từ Polling sang Interrupt.

Cấu hình EXTI.

Cấu hình NVIC.

Xử lý sự kiện trong ISR.

Kết hợp SysTick để chống dội.

Quan sát quá trình tiếp nhận ngắt bằng Debugger.

\---

CHƯƠNG 06. BỘ ĐỊNH THỜI TIMER CƠ BẢN VÀ ĐA NĂNG

6\.1. Vai trò của chương

Giúp sinh viên hiểu Timer là một ngoại vi định thời phần cứng độc lập với CPU, có thể tạo mốc thời gian, đếm sự kiện và phát sinh yêu cầu ngắt.

6\.2. Nội dung định hướng

Mục	Nội dung

6\.1	Tổng quan các bộ Timer trong STM32F407

6\.2	Cấu trúc Timer và các khối chức năng

6\.3	Clock nguồn và TIMxCLK

6\.4	Prescaler – PSC

6\.5	Counter – CNT

6\.6	Auto-reload – ARR

6\.7	Update Event và Update Interrupt Flag

6\.8	Định thời bằng Polling

6\.9	Timer Interrupt

6\.10	External Counter và đếm sự kiện ngoài

6\.3. Nội dung cần nhấn mạnh

Phân biệt PCLK với TIMxCLK.

Tính toán PSC và ARR theo yêu cầu thời gian.

Giải thích quá trình đếm và tràn bộ đếm.

Phân biệt Update Event với việc CPU xử lý ngắt.

Phân biệt Timer đếm theo Clock nội với Timer đếm sự kiện ngoài.

So sánh Timer với SysTick.

6\.4. Liên kết thực hành

Lab 07A: Timer tạo ngắt chu kỳ 1 giây.

Lab 07B: Đếm sự kiện ngoài bằng Timer.

Buổi 7 tập trung định thời nội bộ; Buổi 8 mở rộng sang Timer Interrupt và External Counter.

\---

CHƯƠNG 07. OUTPUT COMPARE VÀ ĐIỀU CHẾ ĐỘ RỘNG XUNG PWM

7\.1. Vai trò của chương

Giúp sinh viên hiểu cơ chế Capture/Compare của Timer và sử dụng phần cứng Timer để tạo tín hiệu đầu ra.

Cần làm rõ Output Compare và PWM là hai nội dung có liên hệ nhưng không đồng nhất.

7\.2. Nội dung định hướng

Mục	Nội dung

7\.1	Tổng quan Capture/Compare

7\.2	Cấu trúc Channel và thanh ghi CCR

7\.3	Nguyên lý Output Compare

7\.4	Các chế độ Output Compare

7\.5	OC Toggle và tạo tín hiệu

7\.6	Nguyên lý PWM

7\.7	PWM Mode 1 và Mode 2

7\.8	Tính toán PSC, ARR và CCR

7\.9	Preload và cập nhật tham số PWM

7\.10	Ứng dụng PWM

7\.3. Nội dung cần nhấn mạnh

Output Compare:

So sánh CNT với CCR.

Xác định thời điểm xảy ra sự kiện so sánh.

Tác động của sự kiện lên chân đầu ra tùy chế độ cấu hình.

Sử dụng OC Toggle tạo tín hiệu vuông bằng phần cứng.

PWM:

Phân biệt chu kỳ và độ rộng xung.

Tính toán tần số và Duty Cycle.

Quan hệ giữa PSC, ARR và CCR.

Cách thay đổi Duty Cycle.

Vai trò của Preload khi cập nhật tham số.

7\.4. Liên kết thực hành

Buổi 9: Output Compare.

Buổi 10: PWM và ứng dụng.

Cần bổ sung bài thực hành Output Compare riêng vì Lab PWM hiện tại chưa thể hiện đầy đủ nội dung này.

\---

CHƯƠNG 08. INPUT CAPTURE VÀ ĐO LƯỜNG TÍN HIỆU

8\.1. Vai trò của chương

Giúp sinh viên sử dụng Timer để ghi nhận thời điểm xuất hiện của các cạnh tín hiệu, từ đó xác định chu kỳ, tần số và Duty Cycle.

8\.2. Nội dung định hướng

Mục	Nội dung

8\.1	Tổng quan Input Capture

8\.2	Cấu trúc Capture Channel

8\.3	Cấu hình cạnh bắt tín hiệu

8\.4	Ghi nhận giá trị CNT vào CCR

8\.5	Đo chu kỳ và tần số

8\.6	Đo độ rộng xung

8\.7	Tính Duty Cycle

8\.8	Xử lý tràn bộ đếm

8\.9	Ứng dụng đo tín hiệu thực tế

8\.3. Liên kết thực hành

Lab 09A cần tổ chức theo hướng:

Cấu hình Timer Input Capture.

Bắt cạnh lên.

Xác định chu kỳ tín hiệu.

Tính tần số.

Bắt các cạnh cần thiết để đo độ rộng xung.

Tính Duty Cycle.

Sử dụng tín hiệu PWM từ Buổi 10 làm tín hiệu đầu vào để đo.

Sản phẩm cuối buổi là hệ thống phát và đo lại tín hiệu bằng hai Timer.

\---

CHƯƠNG 09. TÍCH HỢP KIẾN THỨC VÀ KỸ THUẬT DEBUGGER

9\.1. Vai trò của chương

Chương này tổng hợp các kiến thức đã học để sinh viên có khả năng tổ chức chương trình điều khiển, tích hợp ngoại vi và kiểm tra hoạt động của hệ thống.

9\.2. Nội dung định hướng

Mục	Nội dung

9\.1	Phương pháp tổ chức chương trình nhúng

9\.2	State Machine và FSM

9\.3	Tổ chức các tác vụ và sự kiện

9\.4	Phối hợp GPIO, EXTI và Timer

9\.5	Tích hợp PWM và hiển thị

9\.6	Debugger và các kỹ thuật gỡ lỗi

9\.7	Kiểm thử và đánh giá hệ thống

9\.8	Hoàn thiện sản phẩm và báo cáo

9\.3. Yêu cầu thực hành

Sinh viên cần hoàn thiện một ứng dụng tích hợp có:

Hai nút nhấn điều khiển trạng thái hệ thống.

Timer tạo chu kỳ cập nhật.

PWM điều khiển độ sáng LED.

LCD hoặc LED 7 đoạn hiển thị trạng thái.

FSM tổ chức hoạt động.

Debugger để kiểm tra và sửa lỗi.

Sản phẩm cần có sơ đồ khối, lưu đồ, mã nguồn, kết quả chạy và báo cáo kiểm chứng.

\---

PHẦN III. ĐỊNH HƯỚNG CHI TIẾT 12 BUỔI THỰC HÀNH

BUỔI 1. LÀM QUEN MÔI TRƯỜNG PHÁT TRIỂN VÀ KIT STM32F407

Chương liên kết: Chương 01.

Tài liệu hiện có: Lab 00 – Cài đặt môi trường và làm quen Kit F4VE.

1. Mục tiêu

Sau buổi học, sinh viên có thể:

Cài đặt và sử dụng môi trường phát triển.

Nhận biết cấu trúc project STM32.

Biên dịch, nạp và chạy chương trình trên kit.

Sử dụng Debugger ở mức cơ bản.

Xác định được vị trí cấu hình và mã nguồn cần chỉnh sửa.

1. Kiến thức lý thuyết liên quan

Tổng quan STM32F407VET6.

Cấu trúc hệ thống và Clock Tree.

Quan hệ giữa MCU, project, thư viện HAL và phần cứng.

Quy trình biên dịch, liên kết và nạp chương trình.

1. Bài thực hành

Mã	Nội dung	Mức độ

B1-01	Cài đặt Keil MDK, STM32CubeMX, ST-Link Driver và Device Family Pack	Bắt buộc

B1-02	Mở project mẫu STM32F407VET6	Bắt buộc

B1-03	Kiểm tra cấu hình MCU và Clock Tree	Bắt buộc

B1-04	Biên dịch project và xử lý lỗi cơ bản	Bắt buộc

B1-05	Nạp chương trình và chạy thử trên kit	Bắt buộc

B1-06	Chạy chương trình điều khiển LED PA6 bằng HAL	Bắt buộc

B1-07	Đặt Breakpoint và quan sát biến	Vận dụng

B1-08	Quan sát một số thanh ghi RCC/GPIO	Vận dụng

B1-09	Khảo sát cấu trúc Startup và các file project	Tự học

1. Kiểm chứng

Kiểm tra chương trình biên dịch thành công.

Kiểm tra chương trình chạy trên kit.

Quan sát trạng thái LED.

Sử dụng Breakpoint và Step Into/Step Over.

Nhận biết các file `main.c`, `gpio.c`, `gpio.h`, Startup và file cấu hình.

1. Sản phẩm

Một project mẫu chạy được trên kit, có thể biên dịch, nạp, Debug và xác định vị trí mã nguồn cần chỉnh sửa.

\---

BUỔI 2. C NHÚNG VÀ TRUY CẬP THANH GHI

Chương liên kết: Chương 02.

1. Mục tiêu

Sinh viên sử dụng được các thành phần cơ bản của C trong lập trình nhúng, hiểu cách biểu diễn địa chỉ và thao tác thanh ghi.

1. Bài thực hành

Mã	Nội dung	Mức độ

B2-01	Khai báo biến và sử dụng các kiểu dữ liệu	Bắt buộc

B2-02	Chuyển đổi nhị phân, thập phân và thập lục phân	Bắt buộc

B2-03	Thực hiện phép toán AND, OR, XOR, NOT và dịch bit	Bắt buộc

B2-04	Viết chương trình đặt, xóa, đảo và kiểm tra bit	Bắt buộc

B2-05	Sử dụng hàm, mảng và cấu trúc `struct`	Bắt buộc

B2-06	Khai báo và sử dụng con trỏ	Bắt buộc

B2-07	Phân tích địa chỉ biến và địa chỉ vùng nhớ	Vận dụng

B2-08	Tìm hiểu `volatile` qua biến và thanh ghi	Vận dụng

B2-09	Tính địa chỉ thanh ghi từ Base Address và Offset	Vận dụng

B2-10	Ánh xạ thanh ghi bằng `struct`	Mở rộng

B2-11	Truy cập thanh ghi thông qua CMSIS-Device	Mở rộng

1. Kiểm chứng

Quan sát giá trị biến trong Debugger.

Kiểm tra địa chỉ biến và nội dung vùng nhớ.

Kiểm tra kết quả các phép toán bit.

Đối chiếu địa chỉ thanh ghi với tài liệu kỹ thuật.

Phân tích cấu trúc truy cập GPIO trong CMSIS.

1. Sản phẩm

Sinh viên hoàn thành nhóm chương trình C cơ bản và giải thích được mối liên hệ giữa biến, con trỏ, địa chỉ và thanh ghi ngoại vi.

\---

BUỔI 3. GPIO OUTPUT – ĐIỀU KHIỂN ĐẦU RA

Chương liên kết: Chương 03.

Tài liệu hiện có: Lab 04A – Điều khiển nhấp nháy LED PA6.

1. Mục tiêu

Hiểu cấu trúc và nguyên lý GPIO Output.

Cấu hình được một chân GPIO làm đầu ra.

Điều khiển được LED thông qua GPIO.

Phân biệt mức logic và trạng thái thực tế của LED.

Đối chiếu cách lập trình HAL và CMSIS.

1. Bài thực hành

Mã	Nội dung	Mức độ

B3-01	Cấu hình PA6 ở chế độ Output	Bắt buộc

B3-02	Ghi mức logic 0	Bắt buộc

B3-03	Ghi mức logic 1	Bắt buộc

B3-04	Đảo trạng thái GPIO bằng Toggle	Bắt buộc

B3-05	Điều khiển LED theo chu kỳ	Bắt buộc

B3-06	Điều khiển nhiều LED	Vận dụng

B3-07	Thay đổi chu kỳ nhấp nháy	Vận dụng

B3-08	Đối chiếu HAL và CMSIS	Vận dụng

B3-09	Phân tích thanh ghi MODER, OTYPER và ODR/BSRR	Mở rộng

1. Kiểm chứng

Quan sát trạng thái LED.

Quan sát thanh ghi GPIO.

Đối chiếu trạng thái logic tại chân với trạng thái LED.

Giải thích đặc tính Active-Low của LED D1 tại PA6.

1. Sản phẩm

Chương trình điều khiển một hoặc nhiều LED bằng GPIO Output.

\---

BUỔI 4. GPIO INPUT VÀ ỨNG DỤNG HIỂN THỊ

Chương liên kết: Chương 03.

Tài liệu hiện có: Lab 04B – Đọc nút nhấn và điều khiển LED.

Định hướng: Giữ bài đọc nút nhấn, bổ sung bài thực hành LED 7 đoạn và LCD cơ bản.

1. Mục tiêu

Đọc được trạng thái GPIO Input.

Sử dụng nút nhấn để điều khiển LED.

Hiểu nguyên lý quét LED 7 đoạn.

Hiển thị được số có dấu.

Khởi tạo và hiển thị thông tin trên LCD.

1. Phần A – GPIO Input

Mã	Nội dung	Mức độ

B4-01	Cấu hình PA0 làm GPIO Input	Bắt buộc

B4-02	Đọc trạng thái nút nhấn	Bắt buộc

B4-03	Sử dụng nút nhấn điều khiển LED PA6	Bắt buộc

B4-04	Sử dụng hai nút nhấn điều khiển hai trạng thái LED	Vận dụng

B4-05	Xử lý dội phím ở mức cơ bản	Vận dụng

1. Phần B – Quét LED 7 đoạn

Mã	Nội dung	Mức độ

B4-06	Tìm hiểu cấu trúc và nguyên lý LED 7 đoạn	Bắt buộc

B4-07	Điều khiển một LED 7 đoạn hiển thị số	Bắt buộc

B4-08	Quét nhiều LED 7 đoạn	Bắt buộc

B4-09	Hiển thị số có dấu, ví dụ `-25`	Vận dụng

B4-10	Sử dụng nút nhấn tăng/giảm giá trị hiển thị	Vận dụng

1. Phần C – LCD cơ bản

Mã	Nội dung	Mức độ

B4-11	Tìm hiểu nguyên lý giao tiếp và các chân điều khiển LCD	Bắt buộc

B4-12	Khởi tạo LCD	Bắt buộc

B4-13	Hiển thị một dòng ký tự	Bắt buộc

B4-14	Hiển thị hai dòng thông tin	Vận dụng

B4-15	Hiển thị trạng thái nút nhấn và LED	Vận dụng

1. Kiểm chứng

Quan sát trạng thái đầu vào khi nhấn và thả nút.

Kiểm tra hiện tượng dội phím.

Quan sát quá trình quét LED 7 đoạn.

Kiểm tra nội dung hiển thị trên LCD.

Đối chiếu sơ đồ kết nối thực tế với cấu hình GPIO.

1. Sản phẩm

Một chương trình sử dụng nút nhấn để điều khiển trạng thái và hiển thị thông tin bằng LED 7 đoạn hoặc LCD.

Lưu ý: Cần xác minh sơ đồ chân LED 7 đoạn và LCD theo kit/module thực tế trước khi biên soạn mã nguồn chính thức.

\---

BUỔI 5. SYSTICK VÀ CƠ SỞ THỜI GIAN

Chương liên kết: Chương 04.

Tài liệu hiện có:

Lab 05A – Delay chính xác dùng SysTick.

Lab 05B – Non-blocking Soft Timer và đa nhiệm.

1. Mục tiêu

Hiểu nguyên lý hoạt động của SysTick.

Tính toán được giá trị Reload.

Tạo được khoảng trễ bằng Polling và Interrupt.

Phân biệt Blocking Delay với Non-blocking.

Tổ chức nhiều tác vụ theo chu kỳ.

1. Bài thực hành

Mã	Nội dung	Mức độ

B5-01	Khảo sát cấu trúc SysTick	Bắt buộc

B5-02	Tính giá trị LOAD theo Clock	Bắt buộc

B5-03	Sử dụng Polling kiểm tra COUNTFLAG	Bắt buộc

B5-04	Tạo hàm Delay	Bắt buộc

B5-05	Cấu hình SysTick Interrupt	Bắt buộc

B5-06	Tạo chu kỳ nhấp nháy LED	Vận dụng

B5-07	So sánh Blocking và Non-blocking	Vận dụng

B5-08	Xây dựng Soft Timer	Vận dụng

B5-09	Điều khiển hai LED với hai chu kỳ độc lập	Mở rộng

1. Kiểm chứng

Quan sát thanh ghi SysTick.

Kiểm tra giá trị Reload và Counter.

Đo chu kỳ hoạt động thực tế.

So sánh chương trình sử dụng Delay chặn với chương trình Soft Timer.

1. Sản phẩm

Chương trình điều khiển nhiều tác vụ theo các chu kỳ độc lập mà không phải sử dụng vòng lặp Delay chặn.

\---

BUỔI 6. NVIC VÀ EXTI – XỬ LÝ NGẮT NGOẠI VI

Chương liên kết: Chương 05.

Tài liệu hiện có: Lab 06A – Ngắt ngoại vi EXTI và NVIC.

1. Mục tiêu

Hiểu quá trình phát sinh và xử lý ngắt.

Cấu hình được EXTI và NVIC.

Sử dụng nút nhấn tạo sự kiện ngắt.

Phân biệt xử lý trong ISR và xử lý trong chương trình chính.

Kết hợp SysTick để xử lý dội phím.

1. Bài thực hành

Mã	Nội dung	Mức độ

B6-01	Chuyển chương trình đọc nút từ Polling sang Interrupt	Bắt buộc

B6-02	Cấu hình EXTI cho PA0	Bắt buộc

B6-03	Cấu hình NVIC	Bắt buộc

B6-04	Xử lý sự kiện trong ISR	Bắt buộc

B6-05	Sử dụng biến cờ để chuyển xử lý về `main()`	Vận dụng

B6-06	Quan sát quá trình NVIC tiếp nhận ngắt	Vận dụng

B6-07	Kết hợp SysTick để chống dội	Mở rộng

B6-08	Sử dụng nút nhấn thay đổi trạng thái ứng dụng	Mở rộng

1. Kiểm chứng

Kiểm tra trạng thái EXTI và NVIC.

Quan sát quá trình chương trình chuyển sang ISR.

Kiểm tra biến cờ sự kiện.

So sánh phản ứng của chương trình Polling và Interrupt.

1. Sản phẩm

Chương trình sử dụng nút nhấn tạo sự kiện ngắt để thay đổi trạng thái hệ thống.

\---

BUỔI 7. TIMER – ĐỊNH THỜI BẰNG PHẦN CỨNG

Chương liên kết: Chương 06.

Tài liệu hiện có: Lab 07A – Timer tạo ngắt chu kỳ 1 giây.

1. Mục tiêu

Hiểu cấu trúc và nguyên lý Timer.

Tính được TIMxCLK.

Tính được PSC và ARR.

Cấu hình Timer tạo khoảng thời gian xác định.

Sử dụng Polling kiểm tra sự kiện Timer.

1. Bài thực hành

Mã	Nội dung	Mức độ

B7-01	Khảo sát cấu trúc Timer	Bắt buộc

B7-02	Xác định TIMxCLK	Bắt buộc

B7-03	Tính PSC và ARR	Bắt buộc

B7-04	Cấu hình Timer tạo chu kỳ 1 giây	Bắt buộc

B7-05	Kiểm tra cờ UIF bằng Polling	Bắt buộc

B7-06	Điều khiển LED theo sự kiện Timer	Vận dụng

B7-07	So sánh Timer với SysTick	Vận dụng

B7-08	Thay đổi tham số để tạo chu kỳ khác	Mở rộng

1. Kiểm chứng

Quan sát PSC, ARR và CNT.

Kiểm tra cờ UIF.

Đo chu kỳ hoạt động.

Đối chiếu kết quả tính toán với kết quả thực tế.

1. Sản phẩm

Chương trình sử dụng Timer phần cứng tạo mốc thời gian và điều khiển một thiết bị đầu ra.

\---

BUỔI 8. TIMER INTERRUPT VÀ EXTERNAL COUNTER

Chương liên kết: Chương 06.

Tài liệu hiện có: Lab 07B – Đếm sự kiện ngoài bằng Timer.

1. Mục tiêu

Sử dụng Timer tạo ngắt định kỳ.

Phân biệt Timer định thời và Timer đếm sự kiện.

Cấu hình chế độ đếm sự kiện ngoài.

Đọc và xử lý giá trị CNT.

Xây dựng bộ đếm có hiển thị kết quả.

1. Bài thực hành

Mã	Nội dung	Mức độ

B8-01	Cấu hình Timer tạo ngắt chu kỳ	Bắt buộc

B8-02	Điều khiển LED bằng Timer Interrupt	Bắt buộc

B8-03	Khảo sát chế độ External Counter	Bắt buộc

B8-04	Cấu hình Timer đếm sự kiện ngoài	Bắt buộc

B8-05	Đọc giá trị CNT	Bắt buộc

B8-06	Xây dựng bộ đếm sự kiện	Vận dụng

B8-07	Hiển thị giá trị đếm bằng LED 7 đoạn hoặc LCD	Mở rộng

1. Kiểm chứng

Quan sát trạng thái Timer và giá trị CNT.

Kiểm tra số lần đếm theo số sự kiện đầu vào.

Kiểm tra khả năng tạo ngắt định kỳ.

Đối chiếu kết quả đếm với tín hiệu đầu vào thực tế.

1. Sản phẩm

Bộ đếm sự kiện sử dụng Timer phần cứng, có khả năng hiển thị kết quả.

\---

BUỔI 9. OUTPUT COMPARE – TẠO TÍN HIỆU BẰNG TIMER

Chương liên kết: Chương 07.

Định hướng: Bổ sung bài thực hành Output Compare riêng.

1. Mục tiêu

Hiểu nguyên lý so sánh CNT và CCR.

Cấu hình được Timer ở chế độ Output Compare.

Tạo tín hiệu bằng OC Toggle.

Thay đổi tần số tín hiệu thông qua tham số so sánh.

Kiểm chứng tín hiệu đầu ra bằng thiết bị đo.

1. Bài thực hành

Mã	Nội dung	Mức độ

B9-01	Khảo sát cấu trúc Capture/Compare Channel	Bắt buộc

B9-02	Cấu hình Timer ở chế độ Output Compare	Bắt buộc

B9-03	Quan sát quá trình CNT so sánh với CCR	Bắt buộc

B9-04	Cấu hình OC Toggle	Bắt buộc

B9-05	Tạo tín hiệu vuông	Vận dụng

B9-06	Thay đổi CCR để thay đổi tần số	Vận dụng

B9-07	Đo và kiểm chứng tín hiệu đầu ra	Mở rộng

1. Kiểm chứng

Quan sát giá trị CNT và CCR.

Kiểm tra sự kiện Compare.

Quan sát tín hiệu đầu ra.

Đo tần số bằng Oscilloscope hoặc Logic Analyzer nếu có.

1. Sản phẩm

Chương trình tạo tín hiệu đầu ra bằng phần cứng Timer, không sử dụng vòng lặp phần mềm để liên tục đảo trạng thái GPIO.

\---

BUỔI 10. PWM VÀ ỨNG DỤNG ĐIỀU KHIỂN

Chương liên kết: Chương 07.

Tài liệu hiện có: Lab 08A – PWM điều khiển LED và Servo.

1. Mục tiêu

Hiểu nguyên lý PWM.

Tính toán được PSC, ARR và CCR.

Tạo tín hiệu PWM với tần số xác định.

Điều chỉnh Duty Cycle.

Sử dụng PWM điều khiển LED và Servo.

1. Bài thực hành

Mã	Nội dung	Mức độ

B10-01	Khảo sát PWM Mode 1 và Mode 2	Bắt buộc

B10-02	Tính PSC, ARR và CCR	Bắt buộc

B10-03	Tạo PWM tần số 1 kHz	Bắt buộc

B10-04	Thay đổi Duty Cycle	Bắt buộc

B10-05	Điều khiển độ sáng LED	Vận dụng

B10-06	Điều khiển Servo SG90	Vận dụng

B10-07	Đo tần số và Duty Cycle thực tế	Mở rộng

B10-08	Thay đổi Duty Cycle theo nút nhấn	Mở rộng

1. Kiểm chứng

Quan sát dạng sóng PWM.

Đo tần số, chu kỳ và Duty Cycle.

So sánh kết quả tính toán với kết quả đo.

Kiểm tra đáp ứng của LED hoặc Servo.

1. Sản phẩm

Ứng dụng điều khiển LED hoặc Servo bằng PWM phần cứng.

\---

BUỔI 11. INPUT CAPTURE – ĐO LƯỜNG TÍN HIỆU

Chương liên kết: Chương 08.

Tài liệu hiện có: Lab 09A – Input Capture đo tần số, chu kỳ và Duty Cycle.

1. Mục tiêu

Hiểu cơ chế Input Capture.

Ghi nhận được thời điểm xuất hiện cạnh tín hiệu.

Đo được chu kỳ và tần số.

Đo được độ rộng xung.

Tính được Duty Cycle.

Kết hợp Timer phát và Timer đo tín hiệu.

1. Bài thực hành

Mã	Nội dung	Mức độ

B11-01	Cấu hình Timer Input Capture	Bắt buộc

B11-02	Bắt cạnh lên	Bắt buộc

B11-03	Ghi nhận giá trị CNT vào CCR	Bắt buộc

B11-04	Tính chu kỳ tín hiệu	Bắt buộc

B11-05	Tính tần số	Bắt buộc

B11-06	Đo độ rộng xung	Vận dụng

B11-07	Tính Duty Cycle	Vận dụng

B11-08	Xử lý trường hợp tràn bộ đếm	Mở rộng

B11-09	Đo tín hiệu PWM tạo ra ở Buổi 10	Mở rộng

1. Kiểm chứng

Quan sát các giá trị Capture.

Kiểm tra sự thay đổi CNT và CCR.

Đo tín hiệu bằng thiết bị đo nếu có.

So sánh kết quả Input Capture với kết quả đo bên ngoài.

1. Sản phẩm

Hệ thống phát và đo lại tín hiệu bằng hai Timer, có khả năng xác định tần số và Duty Cycle.

\---

BUỔI 12. TÍCH HỢP VÀ DEBUGGER

Chương liên kết: Chương 09.

Tài liệu hiện có: Nội dung tích hợp và Debugger trong Chương 10 cũ.

1. Mục tiêu

Tổ chức chương trình theo FSM.

Kết hợp GPIO, EXTI, Timer và PWM.

Sử dụng LCD hoặc LED 7 đoạn để hiển thị trạng thái.

Sử dụng Debugger để kiểm tra và sửa lỗi.

Hoàn thiện một ứng dụng có cấu trúc.

1. Yêu cầu ứng dụng tổng hợp

Ứng dụng cần có các chức năng:

Hai nút nhấn điều khiển trạng thái hệ thống.

Timer tạo chu kỳ cập nhật.

PWM điều khiển độ sáng LED.

LCD hoặc LED 7 đoạn hiển thị trạng thái.

FSM quản lý các trạng thái hoạt động.

Debugger phục vụ kiểm tra và phân tích lỗi.

1. Các bước thực hiện

Mã	Nội dung	Mức độ

B12-01	Phân tích yêu cầu ứng dụng	Bắt buộc

B12-02	Xây dựng sơ đồ khối	Bắt buộc

B12-03	Xây dựng FSM và lưu đồ	Bắt buộc

B12-04	Tích hợp GPIO và nút nhấn	Bắt buộc

B12-05	Tích hợp Timer và cơ sở thời gian	Bắt buộc

B12-06	Tích hợp PWM	Bắt buộc

B12-07	Tích hợp hiển thị	Bắt buộc

B12-08	Debugger và xử lý lỗi	Bắt buộc

B12-09	Kiểm thử và hoàn thiện báo cáo	Bắt buộc

1. Kiểm chứng

Kiểm tra từng chức năng độc lập.

Kiểm tra sự phối hợp giữa các ngoại vi.

Kiểm tra các trạng thái của FSM.

Kiểm tra phản ứng của hệ thống với sự kiện nút nhấn.

Sử dụng Debugger để tìm và sửa lỗi.

Đánh giá độ ổn định của chương trình.

1. Sản phẩm

Một ứng dụng tích hợp có:

Sơ đồ khối.

Lưu đồ hoặc FSM.

Mã nguồn.

Kết quả thực nghiệm.

Báo cáo kiểm thử.

Phần giải thích nguyên lý và trả lời câu hỏi.

\---

PHẦN IV. PHÂN LOẠI VÀ TỔ CHỨC LẠI THƯ MỤC LAB

1. Các Lab thuộc phạm vi 12 buổi cơ sở

Lab hiện tại	Định hướng sử dụng

Lab 00	Buổi 1 – Môi trường và Kit

Lab 04A	Buổi 3 – GPIO Output

Lab 04B	Buổi 4 – GPIO Input

Lab 05A	Buổi 5 – SysTick Delay

Lab 05B	Buổi 5 – Non-blocking Soft Timer

Lab 06A	Buổi 6 – NVIC và EXTI

Lab 07A	Buổi 7 – Timer định thời

Lab 07B	Buổi 8 – External Counter

Lab 08A	Buổi 10 – PWM

Lab 09A	Buổi 11 – Input Capture

1. Các Lab cần bổ sung

Lab/bài mới	Nội dung	Buổi

Bổ sung GPIO Application	Quét LED 7 đoạn	4

Bổ sung GPIO Application	LCD cơ bản	4

Bổ sung Output Compare	OC Toggle và tạo tín hiệu	9

Bài tích hợp	FSM, GPIO, EXTI, Timer, PWM và hiển thị	12

Có thể tổ chức LED 7 đoạn và LCD thành các phần trong một Lab ứng dụng GPIO hoặc tách thành các Lab nhỏ tùy khối lượng thực tế. Tuy nhiên, về mặt chương trình, hai nội dung này phải được thể hiện rõ trong Buổi 4.

1. Các Lab chuyển sang học phần Ghép nối ngoại vi

Lab hiện tại	Nội dung	Định hướng

Lab 10A	DMA chép bộ nhớ và Timer kích hoạt DMA	Ghép nối ngoại vi

Lab 11A	ADC đa kênh dùng DMA và DAC	Ghép nối ngoại vi

Lab 12A	UART và Ring Buffer	Ghép nối ngoại vi

Lab 13A	Lưu trữ cấu hình vào Flash nội vi	Ghép nối ngoại vi

Lab 14A	I2C đọc RTC DS3231	Ghép nối ngoại vi

Lab 15A	SPI đọc Flash W25Qxx và MAX7219	Ghép nối ngoại vi

Lab 16A	1-Wire đọc DS18B20	Ghép nối ngoại vi

Việc chuyển phạm vi không đồng nghĩa với loại bỏ các Lab. Cần giữ lại để sử dụng trong học phần Ghép nối ngoại vi, tránh mất công sức biên soạn và bảo đảm tính kế thừa giữa các học phần.

\---

PHẦN V. NGUYÊN TẮC CHUẨN HÓA BÀI THỰC HÀNH

Tất cả Lab thuộc phạm vi 12 buổi cần thống nhất theo cấu trúc sau.

1. Mục tiêu

Nêu rõ sinh viên cần đạt được năng lực gì sau khi hoàn thành bài thực hành. Mục tiêu cần gắn với thao tác cụ thể, tránh sử dụng các từ chung chung như “nắm được” hoặc “hiểu được” mà không có biểu hiện đánh giá.

1. Kiến thức cần sử dụng

Liệt kê các mục lý thuyết có liên quan trực tiếp đến bài thực hành. Cần chỉ rõ chương và mục tương ứng để sinh viên có thể tra cứu.

1. Chuẩn bị

Nêu rõ:

Kit STM32F407VET6.

Module ngoại vi hoặc thiết bị cần thiết.

Phần mềm và phiên bản sử dụng.

Project mẫu nếu có.

Sơ đồ kết nối.

1. Bài thực hành cơ bản

Đây là phần bắt buộc, có hướng dẫn rõ ràng để sinh viên hoàn thành chức năng chính của buổi học.

1. Bài thực hành vận dụng

Yêu cầu sinh viên thay đổi tham số, mở rộng chức năng hoặc giải quyết một tình huống mới dựa trên kiến thức vừa học.

1. Bài thực hành mở rộng

Kết hợp kiến thức của buổi hiện tại với các buổi trước. Không nên đưa kiến thức mới chưa được giới thiệu vào phần bắt buộc.

1. Kiểm chứng

Mỗi Lab cần có yêu cầu kiểm chứng phù hợp:

Quan sát thanh ghi.

Quan sát biến.

Kiểm tra vùng nhớ.

Đo tín hiệu.

Kiểm tra trạng thái phần cứng.

So sánh kết quả lý thuyết và thực nghiệm.

1. Sản phẩm và đánh giá

Sinh viên cần nộp các sản phẩm phù hợp:

Mã nguồn.

Project cấu hình.

Hình ảnh hoặc kết quả chạy.

Kết quả đo kiểm nếu có.

Giải thích nguyên lý hoạt động.

Trả lời câu hỏi kiểm tra.

\---

PHẦN VI. CÁC NỘI DUNG PHẢI ĐỒNG BỘ TRONG TOÀN BỘ GIÁO TRÌNH

1. Chương 00 – Lời nói đầu và Khung đề cương chi tiết

Cần cập nhật đồng bộ các nội dung sau:

Vị trí	Công việc

Mục 2	Cập nhật ma trận CLO – chương – buổi học – bài tập – đánh giá

Mục 3	Giữ bảng phần cứng và Clock Tree chuẩn; rà soát các chân dành cho LED 7 đoạn và LCD

Mục 4.1	Đánh số lại 9 chương

Mục 4.2	Phân loại lại Lab theo 12 buổi

Mục 5.1	Thay bảng phân bổ 14 buổi bằng bảng 12 buổi mới

Các bảng liên kết	Đồng bộ số chương, số buổi và tên Lab

1. Các chương lý thuyết

Mỗi chương cần rà soát:

Tên chương và số thứ tự.

Mục tiêu chương.

Kiến thức tiên quyết.

Nội dung từng mục và tiểu mục.

Ví dụ minh họa.

Bài tập cuối chương.

Liên kết với buổi thực hành.

Phạm vi bắt buộc, tự học và mở rộng.

Không chỉ đổi số chương mà phải kiểm tra các tham chiếu chéo bên trong nội dung.

1. Các Lab

Cần rà soát:

Số thứ tự và tên Lab.

Chương lý thuyết tương ứng.

Buổi thực hành tương ứng.

Mục tiêu và yêu cầu đầu ra.

Cấu hình phần cứng.

Sơ đồ kết nối.

Mã nguồn và phiên bản thư viện.

Nội dung kiểm chứng.

Bài tập vận dụng và mở rộng.

1. Phân biệt nội dung bắt buộc và nội dung tự học

Không phải toàn bộ nội dung lý thuyết đều phải thực hành tại lớp.

Cần phân loại rõ:

Bắt buộc: Kiến thức trực tiếp phục vụ mục tiêu chương và 12 buổi thực hành.

Vận dụng: Kiến thức giúp sinh viên thực hiện yêu cầu mới dựa trên nội dung đã học.

Tự học: Nội dung bổ sung, chuyên sâu hoặc không đủ thời lượng triển khai trên lớp.

Mở rộng: Nội dung tạo tiền đề cho học phần Ghép nối ngoại vi và Hệ thống nhúng.

\---

PHẦN VII. YÊU CẦU ĐỐI VỚI NGƯỜI HIỆU CHỈNH TÀI LIỆU

1. Nguyên tắc hiệu chỉnh

Không viết lại toàn bộ giáo trình ngay từ đầu. Cần rà soát nội dung hiện có, phân loại và chỉ điều chỉnh những phần cần thiết.

Mỗi nội dung được xử lý theo bốn nhóm:

Giữ nguyên: Nội dung đúng, phù hợp và có thể sử dụng.

Chỉnh sửa: Nội dung đúng về định hướng nhưng cần diễn đạt hoặc tổ chức lại.

Bổ sung: Nội dung còn thiếu để bảo đảm liên kết lý thuyết và thực hành.

Chuyển phạm vi: Nội dung thuộc học phần khác hoặc không nằm trong 12 buổi cơ sở.

1. Trình tự thực hiện

Giai đoạn	Công việc	Kết quả cần có

1. `	`Chuẩn hóa Chương 00 và khung 9 chương	Khung giáo trình thống nhất
1. `	`Rà soát Chương 01 mới	Chương nền tảng hoàn chỉnh
1. `	`Rà soát Chương 02 và Chương 03 mới	C nhúng và GPIO phù hợp Buổi 2–4
1. `	`Rà soát Chương 04–06	SysTick, NVIC/EXTI và Timer phù hợp Buổi 5–8
1. `	`Rà soát Chương 07–08	Output Compare, PWM và Input Capture phù hợp Buổi 9–11
1. `	`Rà soát Chương 09	Nội dung tích hợp và Debugger phù hợp Buổi 12
1. `	`Chuẩn hóa hệ thống Lab	Các bài thực hành có cấu trúc thống nhất
1. `	`Đánh giá xuyên suốt	Bảo đảm liên kết lý thuyết – thực hành – ứng dụng
1. Tiêu chí đánh giá sau hiệu chỉnh

Toàn bộ giáo trình cần đáp ứng các tiêu chí:

Kiến thức được sắp xếp từ nền tảng đến ứng dụng.

Không có nội dung lặp lại không cần thiết giữa các chương.

Mỗi buổi thực hành có kiến thức lý thuyết làm nền.

Bài tập có tính kế thừa, tăng dần độ khó.

Sinh viên không chỉ biết sử dụng HAL mà còn hiểu nguyên lý phần cứng.

Debugger được sử dụng xuyên suốt.

Cấu hình phần cứng, chân GPIO và thông số Clock phải thống nhất.

Các Lab nâng cao được phân loại đúng học phần.

Buổi cuối tạo ra sản phẩm tích hợp có thể kiểm thử và đánh giá.

\---

KẾT LUẬN – KHUNG ĐỊNH HƯỚNG ĐƯỢC SỬ DỤNG LÀM CĂN CỨ HIỆU CHỈNH

Khung giáo trình được tổ chức theo trình tự:

Kiến trúc hệ thống → C nhúng → GPIO → SysTick → NVIC/EXTI → Timer → Output Compare/PWM → Input Capture → Tích hợp và Debugger.

Hệ thống 12 buổi thực hành được tổ chức tương ứng:

Làm quen môi trường và kit.

C nhúng và truy cập thanh ghi.

GPIO Output.

GPIO Input và ứng dụng hiển thị.

SysTick và cơ sở thời gian.

NVIC và EXTI.

Timer định thời.

Timer Interrupt và External Counter.

Output Compare.

PWM và ứng dụng.

Input Capture.

Tích hợp và Debugger.

Đây là khung định hướng thống nhất để tiếp tục rà soát hai thư mục lý thuyết và thực hành. Trong quá trình hiệu chỉnh, chỉ thay đổi cấu trúc hoặc nội dung khi có căn cứ chuyên môn rõ ràng; không tự ý mở rộng phạm vi, thay đổi thứ tự kiến thức hoặc làm xáo trộn các nội dung đã được thống nhất.

Yêu cầu cuối cùng: Sau khi hoàn thiện, mỗi chương lý thuyết phải trả lời được câu hỏi “Sinh viên cần hiểu gì?”, mỗi buổi thực hành phải trả lời được câu hỏi “Sinh viên cần làm được gì?”, và toàn bộ học phần phải chứng minh được “Sinh viên có thể tích hợp những kiến thức đó thành một ứng dụng vi điều khiển như thế nào?”.
