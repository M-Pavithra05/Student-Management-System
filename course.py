
from database import get_connection


# --------------------------------
# 1. ADD COURSE
# --------------------------------

def add_course(course_code, course_name, duration, course_fee):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        INSERT INTO courses
        (course_code, course_name, duration, course_fee)
        VALUES (%s, %s, %s, %s)
        """

        values = (
            course_code,
            course_name,
            duration,
            course_fee
        )

        cursor.execute(query, values)
        conn.commit()

        return True, "Course added successfully!"

    except Exception as e:

        conn.rollback()
        return False, str(e)

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 2. VIEW ALL COURSES
# --------------------------------

def get_all_courses():

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT course_id, course_code,
               course_name, duration, course_fee
        FROM courses
        ORDER BY course_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 3. SEARCH COURSE
# --------------------------------

def search_course(keyword):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        SELECT course_id, course_code,
               course_name, duration, course_fee
        FROM courses
        WHERE course_code LIKE %s
        OR course_name LIKE %s
        """

        value = f"%{keyword}%"

        cursor.execute(query, (value, value))

        return cursor.fetchall()

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 4. UPDATE COURSE
# --------------------------------

def update_course(course_id, course_code,
                  course_name, duration, course_fee):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        UPDATE courses
        SET course_code = %s,
            course_name = %s,
            duration = %s,
            course_fee = %s
        WHERE course_id = %s
        """

        values = (
            course_code,
            course_name,
            duration,
            course_fee,
            course_id
        )

        cursor.execute(query, values)
        conn.commit()

        return True, "Course updated successfully!"

    except Exception as e:

        conn.rollback()
        return False, str(e)

    finally:

        cursor.close()
        conn.close()


# --------------------------------
# 5. DELETE COURSE
# --------------------------------

def delete_course(course_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:

        query = """
        DELETE FROM courses
        WHERE course_id = %s
        """

        cursor.execute(query, (course_id,))
        conn.commit()

        return True, "Course deleted successfully!"

    except Exception as e:

        conn.rollback()
        return False, str(e)

    finally:

        cursor.close()
        conn.close()
