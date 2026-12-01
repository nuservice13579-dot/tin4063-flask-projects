import csv
import io
from flask import Flask, render_template, request, jsonify, abort, redirect, Response
from student.utils import calculate_student_info

app = Flask(__name__)


STUDENTS = {
    "DEMO001": {"name": "Sinh viên mẫu 1", "lop": "K47A",
        "scores": {"PMMNM": 8.5, "CSDL": 7.0, "MMT": 9.0}},
    "DEMO002": {"name": "Sinh viên mẫu 2", "lop": "K47A",
        "scores": {"PMMNM": 6.0, "CSDL": 5.5, "MMT": 7.0}},
    "DEMO003": {"name": "Sinh viên mẫu 3", "lop": "K47B",
        "scores": {"PMMNM": 9.5, "CSDL": 9.0}},
    "DEMO004": {"name": "Sinh viên mẫu 4", "lop": "K47B",
        "scores": {"PMMNM": 4.0, "CSDL": 3.5, "MMT": 5.0}},
    "DEMO005": {"name": "Sinh viên mẫu 5", "lop": "K47A",
        "scores": {}},
    "DEMO006": {"name": "Sinh viên mẫu 6", "lop": "K47C",
        "scores": {"PMMNM": 7.5, "MMT": 8.0}},
}

@app.route("/")
def index():
    total_students = len(STUDENTS)
    
    classes = sorted(list(set(std["lop"] for std in STUDENTS.values())))
    total_classes = len(classes)
    
    return render_template("index.html", 
                           total_students=total_students, 
                           total_classes=total_classes)

@app.route("/api/students")
def api_students():
    result = [calculate_student_info(mssv, data) for mssv, data in STUDENTS.items()]
    return jsonify(result)

@app.route("/students")
def list_students():
    selected_lop = request.args.get("lop", "").strip()
    
    all_classes = sorted(list(set(std["lop"] for std in STUDENTS.values())))
    
    filtered_students = []
    
    for mssv, data in STUDENTS.items():
        if selected_lop:
            if data["lop"].lower() != selected_lop.lower():
                continue
                
        student_info = calculate_student_info(mssv, data)
        filtered_students.append(student_info)
        
    return render_template("students.html", 
                           students=filtered_students, 
                           classes=all_classes, 
                           selected_lop=selected_lop)

@app.route("/students/<mssv>")
def student_detail(mssv):
    if mssv not in STUDENTS:
        abort(404, description=f"Không có sinh viên với MSSV = {mssv}.")
    
    student_info = calculate_student_info(mssv, STUDENTS[mssv])
    student_info["scores"] = STUDENTS[mssv].get("scores", {})
    return render_template("student_detail.html", student=student_info)

@app.route("/search")
def search():
    query = request.args.get("q", "").strip()
    results = []

    if query:
        query_lower = query.lower()
        for mssv, data in STUDENTS.items():
            if query_lower in data["name"].lower() or query_lower in mssv.lower():
                student_info = calculate_student_info(mssv, data)
                results.append(student_info)

    return render_template("search.html", query=query, results=results)

@app.route("/students/<mssv>/export-csv")
def export_student_csv(mssv):
    if mssv not in STUDENTS:
        abort(404, description=f"Không có sinh viên với MSSV = {mssv}.")

    student = STUDENTS[mssv]
    
    output = io.StringIO()
    writer = csv.writer(output)

    output.write('\ufeff')

    writer.writerow(["MSSV", student.get("name"), mssv])
    writer.writerow(["Lop", student.get("lop")])
    writer.writerow([])  

    writer.writerow(["Mon hoc / Hoc phan", "Diem"])

    scores = student.get("scores", {})
    if scores:
        for subject, score in scores.items():
            writer.writerow([subject, score])
    else:
        writer.writerow(["Chưa có điểm", ""])

    response = Response(output.getvalue(), mimetype="text/csv")
    response.headers["Content-Disposition"] = f"attachment; filename=bang_diem_{mssv}.csv"
    return response

@app.errorhandler(404)
def page_not_found(e):
    message = getattr(e, 'description', 'Trang không tồn tại.')
    return render_template("404.html", message=message), 404


@app.route("/sv/<mssv>")
def short_student_url(mssv):
    return redirect(f"/students/{mssv}", code=301)


if __name__ == "__main__":
  app.run()
