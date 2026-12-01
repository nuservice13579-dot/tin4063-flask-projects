# Chạy riêng từng project trên Windows

Cần **Git**, **Python 3.11 trở lên** và Internet để cài thư viện lần đầu. Repo riêng tư nên khi clone trên máy mới, hãy đăng nhập bằng tài khoản có quyền truy cập repo.

```text
git clone https://github.com/nuservice13579-dot/tin4063-flask-projects.git
```

Mở thư mục vừa clone trong VS Code. Các ví dụ dưới đây bắt đầu từ thư mục gốc `tin4063-flask-projects`, nơi có tệp `run.py`.

## Cách 1 · PowerShell

Trong terminal PowerShell, chọn một project. Hai lệnh sau chạy MiniBlog.

```powershell
Set-Location .\02-miniblog-jinja2
python ..\run.py
```

Mở [http://127.0.0.1:5000](http://127.0.0.1:5000). Lần đầu, `run.py` tạo `.venv` trong project đang mở, cài thư viện từ `requirements.txt` và khởi động Flask. Các lần sau dùng lại môi trường đã tạo. Nhấn **Ctrl+C** để dừng, rồi quay về gốc repo để chọn project khác.

## Cách 2 · CMD khi PowerShell gặp lỗi

Trong VS Code, chọn **Terminal → mũi tên cạnh dấu + → Command Prompt**. Bạn cũng có thể mở **Command Prompt** từ menu Start. Nếu terminal đã ở gốc repo, dùng hai lệnh sau.

```batch
cd 02-miniblog-jinja2
python ..\run.py
```

Nếu CMD đang ở chỗ khác, thay đường dẫn mẫu bên dưới bằng đường dẫn repo trên máy bạn. Tùy chọn `/d` đổi cả ổ đĩa nếu cần.

```batch
cd /d "C:\duong-dan\tin4063-flask-projects\02-miniblog-jinja2"
python ..\run.py
```

## Cài và chạy Flask thủ công

Dùng các lệnh dưới đây nếu `run.py` báo lỗi hoặc bạn muốn tự cài thư viện. Chạy từ **bên trong thư mục project**, nơi có `app.py` và `requirements.txt`. Cả PowerShell và CMD đều dùng được.

```text
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run
```

Sau khi cài thành công, lần sau chỉ cần chạy dòng cuối. Cách này gọi trực tiếp Python trong `.venv`, nên bạn có thể chạy ngay cả khi PowerShell chặn `Activate.ps1`.

## Chọn thư mục và mở đúng trang

| Thư mục project | Đường dẫn sau địa chỉ localhost |
| --- | --- |
| `01-flask-sinh-vien` | `/students`, `/api/students` |
| `02-miniblog-jinja2` | `/`, `/about`, `/lien-he` |
| `03-ba-form` | `/calculator`, `/tinh-diem`, `/bmi` |
| `04-softdesk` | Mở `/register` tạo tài khoản thử, sau đó vào `/login`. |
| `05-sqlite-sinh-vien` | Mở `/them-mau` một lần để nạp dữ liệu, sau đó vào `/sinh-vien`. |
| `06-quan-ly-sach` | `/`, `/books`, `/categories` |
| `07-cua-hang-sach` | `/books`, `/cart`, `/admin/` |

## Lỗi thường gặp

| Lỗi | Cách xử lý |
| --- | --- |
| Windows báo không tìm thấy `python` | Thử `py -3 --version`. Nếu trả về Python 3.11 trở lên, dùng `py -3 ..\run.py` hoặc `py -3 -m venv .venv` khi cài thủ công. Nếu cả hai lệnh đều lỗi, cài Python rồi mở lại terminal. |
| `Open one of the project folders before running this command` hoặc không thấy `run.py` | Vào một trong bảy thư mục ở bảng trên rồi chạy `python ..\run.py`. |
| `No module named flask` | Cài lại bằng lệnh `pip install -r requirements.txt` ở phần thủ công và chạy bằng đúng `.venv\Scripts\python.exe`. |
| Cổng 5000 đang được dùng | Dừng project cũ bằng **Ctrl+C**, hoặc chạy project mới bằng `python ..\run.py --port 5001` rồi mở [http://127.0.0.1:5001](http://127.0.0.1:5001). Khi chạy thủ công, thêm `--port 5001` sau `run`. |
| Lỗi tải thư viện khi chạy lần đầu | Kiểm tra kết nối Internet rồi chạy lại từ thư mục project để tiếp tục cài. |
