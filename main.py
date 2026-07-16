from fastapi import FastAPI

from database import Base, engine
import models

from routers.course_router import router

Base.metadata.create_all(bind=engine)

app = FastAPI()

app.include_router(router)


@app.get("/")
def home():
    return {
        "message": "Course Management API"
    }

"""
LẤY DANH SÁCH SINH VIÊN CỦA MỘT KHÓA HỌC

=========================================
PHẦN 1: PHÂN TÍCH VÀ ĐỀ XUẤT ĐA GIẢI PHÁP
=========================================

6.1. PHÂN TÍCH ĐẦU VÀO VÀ ĐẦU RA

1. Dữ liệu nào phải được kiểm tra đầu tiên?

Dữ liệu cần kiểm tra đầu tiên là Course.

- Kiểm tra course_id có tồn tại trong cơ sở dữ liệu hay không.
- Nếu khóa học không tồn tại thì trả về lỗi 404.
- Nếu tồn tại mới tiếp tục lấy danh sách sinh viên.

------------------------------------------------------------

2. Điều kiện dùng để lọc Enrollment

Chỉ lấy các bản ghi Enrollment có:

- status = STUDYING
- status = COMPLETED

Không lấy:

- status = CANCELLED

------------------------------------------------------------

3. Điều kiện dùng để lọc Student

Chỉ lấy các sinh viên có:

- status = ACTIVE

Không lấy sinh viên có trạng thái INACTIVE.

------------------------------------------------------------

4. Làm thế nào để loại bỏ sinh viên trùng?

Có thể sử dụng:

- DISTINCT trong câu truy vấn SQL.
- Hoặc lưu id sinh viên vào một tập hợp (set) để kiểm tra trùng.
- Hoặc dùng GROUP BY theo student_id.

Trong SQLAlchemy nên ưu tiên DISTINCT hoặc JOIN hợp lý để tránh dữ liệu trùng.

------------------------------------------------------------

5. Trường hợp nào trả về danh sách rỗng?

API trả về danh sách rỗng khi:

- Khóa học tồn tại.
- Không có Enrollment nào hợp lệ.
- Hoặc tất cả Enrollment đều có trạng thái CANCELLED.
- Hoặc tất cả sinh viên đều ở trạng thái INACTIVE.

Khi đó API vẫn trả về:

total_students = 0

students = []

Không trả về lỗi 404.

============================================================

6.2. ĐỀ XUẤT HAI GIẢI PHÁP

Giải pháp 1: Truy vấn Enrollment rồi dùng vòng lặp

Các bước:

1. Kiểm tra Course tồn tại.
2. Lấy danh sách Enrollment.
3. Duyệt từng Enrollment.
4. Truy vấn Student tương ứng.
5. Kiểm tra Student ACTIVE.
6. Thêm vào danh sách kết quả.
7. Loại bỏ dữ liệu trùng.
8. Sắp xếp theo tên.

Ưu điểm:

- Dễ hiểu.
- Dễ học với người mới.
- Dễ debug.

Nhược điểm:

- Phải thực hiện nhiều câu truy vấn.
- Chậm khi dữ liệu lớn.
- Dễ phát sinh lỗi N+1 Query.

------------------------------------------------------------

Giải pháp 2: Sử dụng JOIN giữa Student và Enrollment

Các bước:

1. Kiểm tra Course tồn tại.
2. JOIN Student với Enrollment.
3. Lọc Enrollment theo trạng thái.
4. Lọc Student ACTIVE.
5. DISTINCT theo Student.
6. ORDER BY full_name.

Ưu điểm:

- Chỉ cần một câu truy vấn.
- Tốc độ nhanh.
- Phù hợp dữ liệu lớn.
- Tận dụng khả năng xử lý của Database.

Nhược điểm:

- Khó hiểu hơn với người mới.
- Câu truy vấn dài hơn.

==================================
PHẦN 2: SO SÁNH VÀ LỰA CHỌN
==================================

6.3. BẢNG SO SÁNH

Tiêu chí

1. Độ dễ hiểu
- Vòng lặp: Rất dễ hiểu.
- JOIN: Khó hơn.

2. Số câu truy vấn
- Vòng lặp: Nhiều.
- JOIN: Một.

3. Tốc độ khi dữ liệu nhỏ
- Vòng lặp: Đáp ứng tốt.
- JOIN: Tốt.

4. Tốc độ khi dữ liệu lớn
- Vòng lặp: Chậm.
- JOIN: Nhanh.

5. Bộ nhớ sử dụng
- Vòng lặp: Cao hơn.
- JOIN: Thấp hơn.

6. Khả năng bảo trì
- Vòng lặp: Dễ sửa.
- JOIN: Dễ mở rộng khi quen SQL.

7. Khả năng mở rộng
- Vòng lặp: Thấp.
- JOIN: Cao.

------------------------------------------------------------

Phân tích

Giải pháp nào dễ hiểu hơn với người mới?

→ Giải pháp dùng vòng lặp.

------------------------------------------------------------

Giải pháp nào tạo nhiều câu truy vấn hơn?

→ Giải pháp dùng vòng lặp.

------------------------------------------------------------

Khi có khoảng 1.000 sinh viên, giải pháp nào phù hợp hơn?

→ Giải pháp JOIN vì chỉ thực hiện một câu truy vấn nên hiệu năng tốt hơn.

------------------------------------------------------------

Giải pháp nào dễ thêm điều kiện lọc?

→ Giải pháp JOIN vì chỉ cần bổ sung điều kiện WHERE hoặc FILTER trong truy vấn.

------------------------------------------------------------

Giải pháp nào có nguy cơ gây chậm API?

→ Giải pháp dùng vòng lặp do phát sinh nhiều câu truy vấn tới cơ sở dữ liệu.

============================================================

6.4. LỰA CHỌN GIẢI PHÁP

Giải pháp được chọn:

Sử dụng JOIN giữa Student và Enrollment.

Lý do lựa chọn:

- Chỉ thực hiện một câu truy vấn.
- Hiệu năng cao.
- Hạn chế lỗi N+1 Query.
- Phù hợp với dữ liệu lớn.
- Dễ tối ưu khi số lượng sinh viên tăng.

Bối cảnh giải pháp còn lại phù hợp:

Giải pháp dùng vòng lặp phù hợp với bài tập nhỏ, dữ liệu ít hoặc khi người mới học SQLAlchemy cần dễ hình dung luồng xử lý.

Sự đánh đổi:

JOIN khó viết hơn nhưng đổi lại hiệu năng tốt hơn. Vòng lặp dễ hiểu hơn nhưng sẽ giảm hiệu năng khi dữ liệu ngày càng lớn.

==================================
PHẦN 3: THIẾT KẾ VÀ TRIỂN KHAI
==================================

6.5. CÁC BƯỚC THỰC HIỆN

Bước 1:
Nhận course_id từ API.

↓

Bước 2:
Kiểm tra Course có tồn tại không.

↓

Nếu không tồn tại

→ Trả về lỗi 404.

↓

Nếu tồn tại

↓

Bước 3:
JOIN Student và Enrollment.

↓

Bước 4:
Lọc Enrollment có trạng thái STUDYING hoặc COMPLETED.

↓

Bước 5:
Lọc Student có trạng thái ACTIVE.

↓

Bước 6:
Loại bỏ sinh viên trùng.

↓

Bước 7:
Sắp xếp theo full_name tăng dần.

↓

Bước 8:
Đếm tổng số sinh viên.

↓

Bước 9:
Trả dữ liệu theo đúng Response Schema.
"""