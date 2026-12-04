
import csv
from pathlib import Path
from datetime import datetime

from database import get_connection


# --------------------------------
# CALCULATE PERCENTAGE
# --------------------------------

def calculate_percentage(marks_obtained, maximum_marks):

    if float(maximum_marks) <= 0:
        return 0.0

    percentage = (
        float(marks_obtained) / float(maximum_marks)
    ) * 100

    return round(percentage, 2)


# --------------------------------
# CALCULATE GRADE
# --------------------------------

def calculate_grade(percentage):

    if percentage >= 90:
        return "A+"

    elif percentage >= 80:
        return "A"

    elif percentage >= 70:
        return "B"

    elif percentage >= 60:
        return "C"

    elif percentage >= 50:
        return "D"

    else:
        return "F"


# --------------------------------
# STUDENT REPORT
# Student details and enrolled courses
# --------------------------------

def get_student_report():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                s.student_id,
                s.student_code,
                s.student_name,
                s.date_of_birth,
                s.gender,
                s.email,
                s.phone,
                c.course_code,
                c.course_name,
                e.enrolment_date
            FROM students s
            LEFT JOIN enrolments e
                ON s.student_id = e.student_id
            LEFT JOIN courses c
                ON e.course_id = c.course_id
            ORDER BY s.student_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# COURSE REPORT
# List of students enrolled in each course
# --------------------------------

def get_course_report():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                c.course_id,
                c.course_code,
                c.course_name,
                c.duration,
                c.course_fee,
                s.student_code,
                s.student_name,
                e.enrolment_date
            FROM courses c
            LEFT JOIN enrolments e
                ON c.course_id = e.course_id
            LEFT JOIN students s
                ON e.student_id = s.student_id
            ORDER BY c.course_name, s.student_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# STUDENT PERFORMANCE REPORT
# --------------------------------

def get_student_performance():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                m.marks_id,
                e.enrolment_id,
                s.student_code,
                s.student_name,
                c.course_code,
                c.course_name,
                m.marks_obtained,
                m.maximum_marks
            FROM marks m
            JOIN enrolments e
                ON m.enrolment_id = e.enrolment_id
            JOIN students s
                ON e.student_id = s.student_id
            JOIN courses c
                ON e.course_id = c.course_id
            ORDER BY s.student_name
        """

        cursor.execute(query)

        records = cursor.fetchall()

        performance_records = []

        for record in records:

            marks_obtained = float(record[6])
            maximum_marks = float(record[7])

            percentage = calculate_percentage(
                marks_obtained,
                maximum_marks
            )

            grade = calculate_grade(percentage)

            performance_records.append((
                record[0],
                record[1],
                record[2],
                record[3],
                record[4],
                record[5],
                marks_obtained,
                maximum_marks,
                percentage,
                grade
            ))

        return performance_records

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# TOP PERFORMERS
# Highest overall percentages
# --------------------------------

def get_top_performers():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                s.student_id,
                s.student_code,
                s.student_name,
                SUM(m.marks_obtained) AS total_marks,
                SUM(m.maximum_marks) AS total_maximum
            FROM students s
            JOIN enrolments e
                ON s.student_id = e.student_id
            JOIN marks m
                ON e.enrolment_id = m.enrolment_id
            GROUP BY
                s.student_id,
                s.student_code,
                s.student_name
            ORDER BY
                (SUM(m.marks_obtained) /
                NULLIF(SUM(m.maximum_marks), 0)) DESC
        """

        cursor.execute(query)

        records = cursor.fetchall()

        result = []

        for record in records:

            total_marks = float(record[3])
            total_maximum = float(record[4])

            percentage = calculate_percentage(
                total_marks,
                total_maximum
            )

            grade = calculate_grade(percentage)

            result.append((
                record[0],
                record[1],
                record[2],
                total_marks,
                total_maximum,
                percentage,
                grade
            ))

        return result

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# COURSE PERFORMANCE
# Average performance for each course
# --------------------------------

def get_course_performance():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                c.course_id,
                c.course_code,
                c.course_name,
                COUNT(m.marks_id) AS total_results,
                AVG(
                    (m.marks_obtained /
                    NULLIF(m.maximum_marks, 0)) * 100
                ) AS average_percentage
            FROM courses c
            LEFT JOIN enrolments e
                ON c.course_id = e.course_id
            LEFT JOIN marks m
                ON e.enrolment_id = m.enrolment_id
            GROUP BY
                c.course_id,
                c.course_code,
                c.course_name
            ORDER BY c.course_name
        """

        cursor.execute(query)

        records = cursor.fetchall()

        result = []

        for record in records:

            average = record[4]

            if average is not None:
                average = round(float(average), 2)

            result.append((
                record[0],
                record[1],
                record[2],
                record[3],
                average
            ))

        return result

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# COURSE-WISE ENROLMENT SUMMARY
# Used for chart
# --------------------------------

def get_course_enrolment_summary():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                c.course_name,
                COUNT(e.enrolment_id) AS total_students
            FROM courses c
            LEFT JOIN enrolments e
                ON c.course_id = e.course_id
            GROUP BY
                c.course_id,
                c.course_name
            ORDER BY c.course_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# STUDENT PERFORMANCE COMPARISON
# Used for chart
# --------------------------------

def get_student_performance_comparison():

    records = get_student_performance()

    comparison = []

    for record in records:

        student_name = record[3]
        course_name = record[5]
        percentage = record[8]

        label = f"{student_name} - {course_name}"

        comparison.append((
            label,
            percentage
        ))

    return comparison


# --------------------------------
# EXPORT STUDENT PERFORMANCE TO CSV
# --------------------------------

def export_student_performance_csv(file_path=None):

    records = get_student_performance()

    if not file_path:

        export_folder = Path(__file__).resolve().parent / "exports"

        export_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        file_name = (
            "student_performance_"
            + datetime.now().strftime("%Y%m%d_%H%M%S")
            + ".csv"
        )

        file_path = export_folder / file_name

    file_path = Path(file_path)

    file_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    headers = [
        "Marks ID",
        "Enrolment ID",
        "Student Code",
        "Student Name",
        "Course Code",
        "Course Name",
        "Marks Obtained",
        "Maximum Marks",
        "Percentage",
        "Grade"
    ]

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as csv_file:

        writer = csv.writer(csv_file)

        writer.writerow(headers)

        writer.writerows(records)

    return str(file_path)


# --------------------------------
# COURSE-WISE ENROLMENT CHART
# Matplotlib
# --------------------------------

def generate_course_enrolment_chart():

    records = get_course_enrolment_summary()

    if not records:

        raise ValueError("No course data available for chart.")

    try:

        import matplotlib.pyplot as plt

    except ImportError:

        raise ImportError(
            "Matplotlib is not installed. "
            "Run: python -m pip install matplotlib"
        )

    course_names = [str(row[0]) for row in records]

    student_counts = [
        int(row[1]) for row in records
    ]

    plt.figure(figsize=(10, 5))

    plt.bar(course_names, student_counts)

    plt.title("Course-wise Student Enrolment")

    plt.xlabel("Course Name")

    plt.ylabel("Number of Students")

    plt.xticks(rotation=30, ha="right")

    plt.tight_layout()

    export_folder = Path(__file__).resolve().parent / "exports"

    export_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    chart_path = export_folder / "course_enrolment_chart.png"

    plt.savefig(chart_path)

    plt.close()

    return str(chart_path)


# --------------------------------
# STUDENT PERFORMANCE COMPARISON CHART
# Matplotlib
# --------------------------------

def generate_student_performance_chart():

    records = get_student_performance_comparison()

    if not records:

        raise ValueError(
            "No student performance data available for chart."
        )

    try:

        import matplotlib.pyplot as plt

    except ImportError:

        raise ImportError(
            "Matplotlib is not installed. "
            "Run: python -m pip install matplotlib"
        )

    labels = [str(row[0]) for row in records]

    percentages = [
        float(row[1]) for row in records
    ]

    plt.figure(figsize=(12, 6))

    plt.bar(labels, percentages)

    plt.title("Student Performance Comparison")

    plt.xlabel("Student - Course")

    plt.ylabel("Percentage")

    plt.ylim(0, 100)

    plt.xticks(rotation=45, ha="right")

    plt.tight_layout()

    export_folder = Path(__file__).resolve().parent / "exports"

    export_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    chart_path = export_folder / "student_performance_chart.png"

    plt.savefig(chart_path)

    plt.close()

    return str(chart_path)
