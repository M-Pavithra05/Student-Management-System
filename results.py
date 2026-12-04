
from decimal import Decimal, InvalidOperation

from database import get_connection


# --------------------------------
# CALCULATE PERCENTAGE
# --------------------------------

def calculate_percentage(marks_obtained, maximum_marks):

    obtained = Decimal(str(marks_obtained))
    maximum = Decimal(str(maximum_marks))

    if maximum <= 0:
        raise ValueError("Maximum marks must be greater than zero.")

    if obtained < 0:
        raise ValueError("Marks obtained cannot be negative.")

    if obtained > maximum:
        raise ValueError(
            "Marks obtained cannot exceed maximum marks."
        )

    percentage = (obtained / maximum) * Decimal("100")

    return round(percentage, 2)


# --------------------------------
# CALCULATE GRADE
# --------------------------------

def calculate_grade(percentage):

    percentage = Decimal(str(percentage))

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
# GET ENROLMENTS FOR RESULTS
# --------------------------------

def get_enrolments_for_results():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        query = """
            SELECT
                e.enrolment_id,
                s.student_code,
                s.student_name,
                c.course_code,
                c.course_name
            FROM enrolments e
            JOIN students s
                ON e.student_id = s.student_id
            JOIN courses c
                ON e.course_id = c.course_id
            ORDER BY e.enrolment_id DESC
        """

        cursor.execute(query)

        return cursor.fetchall()

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# ADD STUDENT RESULT
# --------------------------------

def add_result(enrolment_id, marks_obtained, maximum_marks):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        obtained = Decimal(str(marks_obtained))
        maximum = Decimal(str(maximum_marks))

        # Validate marks

        calculate_percentage(obtained, maximum)

        # Check valid enrolment

        cursor.execute(
            """
            SELECT enrolment_id
            FROM enrolments
            WHERE enrolment_id = %s
            """,
            (enrolment_id,)
        )

        enrolment = cursor.fetchone()

        if enrolment is None:

            return False, "Invalid enrolment selected!"

        # Check duplicate result

        cursor.execute(
            """
            SELECT marks_id
            FROM marks
            WHERE enrolment_id = %s
            """,
            (enrolment_id,)
        )

        existing_result = cursor.fetchone()

        if existing_result:

            return False, "Result already exists for this enrolment!"

        # Insert result

        cursor.execute(
            """
            INSERT INTO marks
            (
                enrolment_id,
                marks_obtained,
                maximum_marks
            )
            VALUES (%s, %s, %s)
            """,
            (
                enrolment_id,
                obtained,
                maximum
            )
        )

        connection.commit()

        return True, "Student result saved successfully!"

    except (InvalidOperation, ValueError) as e:

        connection.rollback()

        return False, str(e)

    except Exception as e:

        connection.rollback()

        return False, f"Database Error: {str(e)}"

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# UPDATE EXISTING RESULT
# --------------------------------

def update_result(marks_id, marks_obtained, maximum_marks):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        obtained = Decimal(str(marks_obtained))
        maximum = Decimal(str(maximum_marks))

        # Validate marks

        calculate_percentage(obtained, maximum)

        # Check result exists

        cursor.execute(
            """
            SELECT marks_id
            FROM marks
            WHERE marks_id = %s
            """,
            (marks_id,)
        )

        existing_result = cursor.fetchone()

        if existing_result is None:

            return False, "Result record not found!"

        # Update marks

        cursor.execute(
            """
            UPDATE marks
            SET
                marks_obtained = %s,
                maximum_marks = %s
            WHERE marks_id = %s
            """,
            (
                obtained,
                maximum,
                marks_id
            )
        )

        connection.commit()

        return True, "Student result updated successfully!"

    except (InvalidOperation, ValueError) as e:

        connection.rollback()

        return False, str(e)

    except Exception as e:

        connection.rollback()

        return False, f"Database Error: {str(e)}"

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# GET ALL RESULTS
# --------------------------------

def get_all_results():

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
            ORDER BY m.marks_id DESC
        """

        cursor.execute(query)

        records = cursor.fetchall()

        result_list = []

        for record in records:

            marks_id = record[0]
            enrolment_id = record[1]
            student_code = record[2]
            student_name = record[3]
            course_code = record[4]
            course_name = record[5]
            marks_obtained = record[6]
            maximum_marks = record[7]

            percentage = calculate_percentage(
                marks_obtained,
                maximum_marks
            )

            grade = calculate_grade(percentage)

            result_list.append((
                marks_id,
                enrolment_id,
                student_code,
                student_name,
                course_code,
                course_name,
                marks_obtained,
                maximum_marks,
                percentage,
                grade
            ))

        return result_list

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# SEARCH RESULTS
# --------------------------------

def search_results(keyword):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        search_value = f"%{keyword}%"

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
            WHERE
                s.student_code LIKE %s
                OR s.student_name LIKE %s
                OR c.course_code LIKE %s
                OR c.course_name LIKE %s
            ORDER BY m.marks_id DESC
        """

        cursor.execute(
            query,
            (
                search_value,
                search_value,
                search_value,
                search_value
            )
        )

        records = cursor.fetchall()

        result_list = []

        for record in records:

            percentage = calculate_percentage(
                record[6],
                record[7]
            )

            grade = calculate_grade(percentage)

            result_list.append((
                record[0],
                record[1],
                record[2],
                record[3],
                record[4],
                record[5],
                record[6],
                record[7],
                percentage,
                grade
            ))

        return result_list

    finally:

        cursor.close()
        connection.close()
