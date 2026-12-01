import os
from secrets import token_hex
from werkzeug.security import check_password_hash, generate_password_hash
from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_wtf import CSRFProtect, FlaskForm
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import String, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import Email, EqualTo, Length, DataRequired, ValidationError
from datetime import timedelta

TEXT = {'Content-Type': 'text/plain; charset=utf-8'}


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)

app = Flask(__name__)
CSRFProtect(app)
app.permanent_session_lifetime = timedelta(days=7)
app.secret_key = os.environ.get("SECRET_KEY") or token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///qlsv.db'
db.init_app(app)

USERS = {}
USER_EMAILS = {}


class Student(db.Model):
    id: Mapped[int] = mapped_column(primary_key=True)
    mssv: Mapped[str] = mapped_column(String(10), unique=True)
    name: Mapped[str] = mapped_column(String(100))
    gpa: Mapped[float] = mapped_column(default=0.0)

    def __repr__(self):
        return f'<Student {self.mssv} {self.name}>'


with app.app_context():
    db.create_all()


@app.get('/them-mau')
def add_sample():
    total = db.session.scalar(db.select(func.count(Student.id)))
    if total > 0:
        return f'Đã có {total} sinh viên, không thêm nữa.'

    an = Student(mssv='DEMO001', name='Sinh viên mẫu 1', gpa=8.5)

    before = an.id
    db.session.add(an)
    db.session.add_all([
        Student(mssv='DEMO002', name='Sinh viên mẫu 2', gpa=6.8),
        Student(mssv='DEMO003', name='Sinh viên mẫu 3', gpa=9.1),
        Student(mssv='DEMO004', name='Sinh viên mẫu 4', gpa=4.5),
        Student(mssv='DEMO005', name='Sinh viên mẫu 5', gpa=7.4),
    ])

    db.session.commit()

    return (
        f'Đã thêm 5 sinh viên. id của An: '
        f'trước commit = {before}, '
        f'sau commit = {an.id}'
    )


@app.get('/thu-truy-van')
def try_queries():
    if db.session.scalar(db.select(func.count(Student.id))) == 0:
        return 'Chưa có dữ liệu, hãy mở /them-mau trước.'

    lines = []
    lines.append(f'1. get(3): {db.session.get(Student, 3)}')
    lines.append(f'2. get(99): {db.session.get(Student, 99)}')

    everyone = db.session.execute(
        db.select(Student)
    ).scalars().all()
    lines.append(f'3. Tất cả: {len(everyone)} sinh viên')

    stmt = (
        db.select(Student)
        .where(Student.gpa >= 8)
        .order_by(Student.gpa.desc())
    )
    good = db.session.execute(stmt).scalars().all()
    lines.append(f'4. Điểm >= 8: {good}')

    binh = db.session.scalar(
        db.select(Student).filter_by(mssv='DEMO002')
    )
    lines.append(f'5. MSSV DEMO002: {binh}')

    count = db.session.scalar(
        db.select(func.count(Student.id))
    )
    avg = db.session.scalar(
        db.select(func.avg(Student.gpa))
    )
    lines.append(f'6. Số SV: {count}, điểm TB: {avg:.2f}')

    return '\n'.join(lines), TEXT


@app.get('/sinh-vien')
def students():
    student_list = db.session.execute(
        db.select(Student).order_by(Student.id)
    ).scalars().all()
    return render_template('students.html', students=student_list)


class RegistrationForm(FlaskForm):
    username = StringField(
        "Tên đăng nhập",
        validators=[DataRequired(), Length(min=3, max=30)],
    )
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField(
        "Mật khẩu",
        validators=[DataRequired(), Length(min=6)],
    )
    confirm_password = PasswordField(
        "Xác nhận mật khẩu",
        validators=[DataRequired(), EqualTo("password", message="Mật khẩu không khớp.")],
    )
    submit = SubmitField("Đăng ký")

    def validate_username(self, field):
        if field.data in USERS:
            raise ValidationError("Tên đăng nhập đã tồn tại.")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        # Thêm dòng này để lấy giá trị checkbox remember
        remember = request.form.get('remember') 

        if username in USERS and check_password_hash(USERS[username], password):
            session.clear()
            session['user'] = username
            session.permanent = bool(remember)
            flash(f"Đăng nhập thành công. Xin chào {username}!", "success")
            
            return redirect(url_for('index'))
        else:
            flash("Sai tên đăng nhập hoặc mật khẩu.", "danger")
            return render_template('login.html', username=username)

    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user' in session:
        return redirect(url_for('index'))

    form = RegistrationForm()
    if form.validate_on_submit():
        USERS[form.username.data] = generate_password_hash(form.password.data)
        USER_EMAILS[form.username.data] = form.email.data
        flash("Đăng ký thành công. Bạn có thể đăng nhập ngay.", "success")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


@app.route('/profile')
def profile():
    if 'user' not in session:
        flash("Vui lòng đăng nhập...", "warning")
        return redirect(url_for('login'))
    return render_template('profile.html')


# Ba công cụ của module features, dùng chung giao diện SoftDesk.
@app.route('/calculator', methods=['GET', 'POST'])
def calculator():
    result = None
    error = None
    a = ''
    b = ''
    op = '+'

    if request.method == 'POST':
        a = request.form.get('a', '').strip()
        b = request.form.get('b', '').strip()
        op = request.form.get('op', '+')

        try:
            num1 = float(a)
            num2 = float(b)
            if op == '+':
                result = num1 + num2
            elif op == '-':
                result = num1 - num2
            elif op == '*':
                result = num1 * num2
            elif op == '/':
                if num2 == 0:
                    error = "Không thể chia cho 0!"
                else:
                    result = num1 / num2
            else:
                error = "Phép toán không hợp lệ."

            if result is not None and result.is_integer():
                result = int(result)
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('calculator.html', result=result, error=error, a=a, b=b, op=op)


@app.route('/tinh-diem', methods=['GET', 'POST'])
def calc_grade():
    result = None
    grade = None
    error = None
    cc = ''
    gk = ''
    ck = ''

    if request.method == 'POST':
        cc = request.form.get('cc', '').strip()
        gk = request.form.get('gk', '').strip()
        ck = request.form.get('ck', '').strip()

        try:
            val_cc = float(cc)
            val_gk = float(gk)
            val_ck = float(ck)
            if not all(0 <= value <= 10 for value in (val_cc, val_gk, val_ck)):
                error = "Điểm số phải nằm trong khoảng từ 0 đến 10!"
            else:
                result = round(val_cc * 0.1 + val_gk * 0.3 + val_ck * 0.6, 2)
                if result >= 8.5:
                    grade = 'A'
                elif result >= 7:
                    grade = 'B'
                elif result >= 5.5:
                    grade = 'C'
                elif result >= 4:
                    grade = 'D'
                else:
                    grade = 'F'
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('grade.html', result=result, grade=grade, error=error, cc=cc, gk=gk, ck=ck)


@app.route('/bmi', methods=['GET', 'POST'])
def calc_bmi():
    bmi = None
    category = None
    error = None
    height = ''
    weight = ''

    if request.method == 'POST':
        height = request.form.get('height', '').strip()
        weight = request.form.get('weight', '').strip()

        try:
            val_h = float(height)
            val_w = float(weight)
            if val_h <= 0 or val_w <= 0:
                error = "Chiều cao và cân nặng phải lớn hơn 0!"
            else:
                bmi = round(val_w / ((val_h / 100) ** 2), 2)
                if bmi < 18.5:
                    category = "Gầy (Thiếu cân)"
                elif bmi < 23:
                    category = "Bình thường"
                elif bmi < 25:
                    category = "Thừa cân"
                else:
                    category = "Béo phì"
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('bmi.html', bmi=bmi, category=category, error=error, height=height, weight=weight)


@app.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash("Bạn đã đăng xuất.", "info")
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run()