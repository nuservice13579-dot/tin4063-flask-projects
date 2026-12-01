# TIN4063.001 · Bảy project Flask thực hành

Mỗi thư mục là một ứng dụng Flask độc lập. Cần Git, Python 3.11 trở lên và Internet để cài thư viện ở lần chạy đầu. Bản này được kiểm tra trên Windows với Python 3.14.

## Clone và chạy

```bash
git clone https://github.com/nuservice13579-dot/tin4063-flask-projects.git
cd tin4063-flask-projects/01-flask-sinh-vien
python ../run.py
```

Mở **http://127.0.0.1:5000**. Lần đầu, `run.py` tự tạo `.venv` trong project và cài từ `requirements.txt`. Những lần sau dùng lại môi trường đó. Với máy dùng lệnh `python3` hoặc `py`, thay `python` bằng lệnh tương ứng. Repo riêng tư nên máy mới cần đăng nhập GitHub bằng tài khoản có quyền clone.

Để chạy bài khác, dừng bài hiện tại bằng **Ctrl+C**, vào thư mục mới và dùng lại `python ../run.py`. Để chạy hai bài cùng lúc, đặt cổng khác, ví dụ `python ../run.py --port 5001`.

| Project | Trang và thao tác để bắt đầu |
| --- | --- |
| [01-flask-sinh-vien](01-flask-sinh-vien/) | `/students` để lọc lớp và mở bảng điểm. `/api/students` xem JSON. Trang chi tiết của sinh viên có điểm cho tải CSV. |
| [02-miniblog-jinja2](02-miniblog-jinja2/) | `/`, `/about`, `/lien-he` và `/api/posts`. Bài MiniBlog dựng lại từ bài giảng và ảnh của Chương 4. |
| [03-ba-form](03-ba-form/) | `/calculator`, `/tinh-diem` và `/bmi`. |
| [04-softdesk](04-softdesk/) | Mở `/register`, tạo tài khoản thử, rồi vào `/login`. Tài khoản demo mới được lưu trong bộ nhớ của tiến trình. |
| [05-sqlite-sinh-vien](05-sqlite-sinh-vien/) | Mở `/them-mau` một lần để nạp mẫu, rồi xem `/sinh-vien` và `/thu-truy-van`. SQLite tự tạo `instance/qlsv.db`. |
| [06-quan-ly-sach](06-quan-ly-sach/) | `/` để xem dashboard, `/books` quản lý sách và `/categories` quản lý thể loại. SQLite và dữ liệu mẫu tự tạo lúc chạy. |
| [07-cua-hang-sach](07-cua-hang-sach/) | `/books`, `/cart`, `/checkout` và `/admin/`. SQLite và dữ liệu mẫu tự tạo lúc chạy. Dùng thông tin giả khi thử. |

Các bài dùng dữ liệu minh họa và chạy trên localhost. SQLite, ảnh tải lên và môi trường ảo được giữ ở máy chạy. Khu vực quản trị của bài cửa hàng phục vụ thực hành cục bộ.

Mã dự án dùng [MIT](LICENSE). Thông báo bản quyền của Bootstrap và Bootstrap Icons đi cùng các tài nguyên tương ứng.
