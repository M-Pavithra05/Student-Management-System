
from database import get_connection


# 1. Add Student
def add_student(student_code, student_name, dob, gender, email, phone):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        INSERT INTO students
        (student_code, student_name, date_of_birth,
         gender, email, phone)
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            student_code,
            student_name,
            dob,
            gender,
            email,
            phone
        )

        cursor.execute(query, values)
        conn.commit()

        return True, "Student added successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


# 2. View All Students
def get_all_students():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT student_id, student_code, student_name,
                   date_of_birth, gender, email, phone
            FROM students
            ORDER BY student_id DESC
        """)

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# 3. Search Student
def search_student(keyword):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        SELECT student_id, student_code, student_name,
               date_of_birth, gender, email, phone
        FROM students
        WHERE student_code LIKE %s
        OR student_name LIKE %s
        """

        value = f"%{keyword}%"

        cursor.execute(query, (value, value))

        return cursor.fetchall()

    finally:
        cursor.close()
        conn.close()


# 4. Update Student
def update_student(student_id, student_code, student_name,
                   dob, gender, email, phone):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
        UPDATE students
        SET student_code=%s,
            student_name=%s,
            date_of_birth=%s,
            gender=%s,
            email=%s,
            phone=%s
        WHERE student_id=%s
        """

        values = (
            student_code,
            student_name,
            dob,
            gender,
            email,
            phone,
            student_id
        )

        cursor.execute(query, values)
        conn.commit()

        return True, "Student updated successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()


# 5. Delete Student
def delete_student(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE student_id=%s",
            (student_id,)
        )

        conn.commit()

        return True, "Student deleted successfully!"

    except Exception as e:
        conn.rollback()
        return False, str(e)

    finally:
        cursor.close()
        conn.close()
