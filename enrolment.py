
from database import get_connection


# --------------------------------
# 1. GET REGISTERED STUDENTS
# --------------------------------

def get_students_for_enrolment():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT student_id, student_code, student_name
        FROM students
        ORDER BY student_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 2. GET AVAILABLE COURSES
# --------------------------------

def get_courses_for_enrolment():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT course_id, course_code, course_name
        FROM courses
        ORDER BY course_name
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 3. ADD ENROLMENT
# --------------------------------

def add_enrolment(student_id, course_id, enrolment_date):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        # Check whether student exists

        cursor.execute(
            "SELECT student_id FROM students WHERE student_id = %s",
            (student_id,)
        )

        if cursor.fetchone() is None:

            return False, "Selected student does not exist!"

        # Check whether course exists

        cursor.execute(
            "SELECT course_id FROM courses WHERE course_id = %s",
            (course_id,)
        )

        if cursor.fetchone() is None:

            return False, "Selected course does not exist!"

        # Check duplicate enrolment

        duplicate_query = """
        SELECT enrolment_id
        FROM enrolments
        WHERE student_id = %s AND course_id = %s
        """

        cursor.execute(
            duplicate_query,
            (student_id, course_id)
        )

        if cursor.fetchone() is not None:

            return False, "This student is already enrolled in this course!"

        # Insert enrolment

        query = """
        INSERT INTO enrolments
        (student_id, course_id, enrolment_date)
        VALUES (%s, %s, %s)
        """

        values = (
            student_id,
            course_id,
            enrolment_date
        )

        cursor.execute(query, values)

        conn.commit()

        return True, "Student enrolled successfully!"

    except Exception as e:

        conn.rollback()
        return False, str(e)

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 4. VIEW ALL ENROLMENTS
# --------------------------------

def get_all_enrolments():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT
            e.enrolment_id,
            s.student_code,
            s.student_name,
            c.course_code,
            c.course_name,
            e.enrolment_date

        FROM enrolments e

        INNER JOIN students s
        ON e.student_id = s.student_id

        INNER JOIN courses c
        ON e.course_id = c.course_id

        ORDER BY e.enrolment_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 5. SEARCH ENROLMENTS
# --------------------------------

def search_enrolments(keyword):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT
            e.enrolment_id,
            s.student_code,
            s.student_name,
            c.course_code,
            c.course_name,
            e.enrolment_date

        FROM enrolments e

        INNER JOIN students s
        ON e.student_id = s.student_id

        INNER JOIN courses c
        ON e.course_id = c.course_id

        WHERE
            s.student_code LIKE %s
            OR s.student_name LIKE %s
            OR c.course_code LIKE %s
            OR c.course_name LIKE %s

        ORDER BY e.enrolment_id DESC
        """

        value = f"%{keyword}%"

        cursor.execute(
            query,
            (value, value, value, value)
        )

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()
