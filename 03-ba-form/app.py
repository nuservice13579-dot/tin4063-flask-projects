from flask import Flask, render_template, request

app = Flask(__name__)

# Trang chủ Router '/' hiển thị trang base
@app.route('/')
def index():
    return render_template('base.html')

# Bài 1: Máy tính
@app.route('/calculator', methods=['GET', 'POST'])
def calculator():
    result = None
    error = None
    a = ''
    b = ''
    op = '+'

    if request.method == 'POST':
        a = request.form.get('a', '')
        b = request.form.get('b', '')
        op = request.form.get('op', '+').strip()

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
                error = "Phép toán không hợp lệ. Hãy dùng +, -, * hoặc /."

            if result is not None and result.is_integer():
                result = int(result)
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('calculator.html', result=result, error=error, a=a, b=b, op=op)

# Bài 2: Tính điểm học phần
@app.route('/tinh-diem', methods=['GET', 'POST'])
def calc_grade():
    result = None
    error = None
    grade = None
    cc = ''
    gk = ''
    ck = ''

    if request.method == 'POST':
        cc = request.form.get('cc', '')
        gk = request.form.get('gk', '')
        ck = request.form.get('ck', '')

        try:
            val_cc = float(cc)
            val_gk = float(gk)
            val_ck = float(ck)

            if not (0 <= val_cc <= 10 and 0 <= val_gk <= 10 and 0 <= val_ck <= 10):
                error = "Điểm số phải nằm trong khoảng từ 0 đến 10!"
            else:
                total = (val_cc * 0.1) + (val_gk * 0.3) + (val_ck * 0.6)
                result = round(total, 2)

                if result >= 8.5:
                    grade = 'A'
                elif result >= 7.0:
                    grade = 'B'
                elif result >= 5.5:
                    grade = 'C'
                elif result >= 4.0:
                    grade = 'D'
                else:
                    grade = 'F'
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('grade.html', result=result, grade=grade, error=error, cc=cc, gk=gk, ck=ck)

# Bài 3: Tính BMI
@app.route('/bmi', methods=['GET', 'POST'])
def calc_bmi():
    bmi = None
    category = None
    error = None
    height = ''
    weight = ''

    if request.method == 'POST':
        height = request.form.get('height', '')
        weight = request.form.get('weight', '')

        try:
            val_h = float(height)
            val_w = float(weight)

            if val_h <= 0 or val_w <= 0:
                error = "Chiều cao và cân nặng phải lớn hơn 0!"
            else:
                h_m = val_h / 100
                bmi_val = val_w / (h_m * h_m)
                bmi = round(bmi_val, 2)

                if bmi < 18.5:
                    category = "Gầy (Thiếu cân)"
                elif 18.5 <= bmi < 23.0:
                    category = "Bình thường"
                elif 23.0 <= bmi < 25.0:
                    category = "Thừa cân"
                else:
                    category = "Béo phì"
        except ValueError:
            error = "Vui lòng nhập đúng định dạng số!"

    return render_template('bmi.html', bmi=bmi, category=category, error=error, height=height, weight=weight)

if __name__ == '__main__':
    app.run()
