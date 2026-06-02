TEST_CASES = [
    # {
    #     "level": "easy",
    #     "input": "A teacher teaches students"
    # },
    # {
    #     "level": "easy",
    #     "input": "A customer places multiple orders"
    # },
    # {
    #     "level": "medium",
    #     "input": "A user creates posts and likes comments"
    # },
    # {
    #     "level": "medium",
    #     "input": "A student enrolls in courses and submits assignments"
    # },
    # {
    #     "level": "hard",
    #     "input": "A student enrolls in courses and submits assignments while teachers evaluate assignments"
    # },
    # {
    #     "level": "cardinality",
    #     "input": "A customer places many orders"
    # },
    # {
    #     "level": "weak",
    #     "input": "An order item belongs to an order"
    # },
    # {
    #     "level": "attribute",
    #     "input": "A student has name, roll number, and email"
    # },
    # {
    #     "level": "invalid",
    #     "input": "Beautiful dashboard quickly and silently"
    # },
    {
        "level": "multi_sentence",
        "input": (
            "A library contains libraries, books, authors and patrons. "
            "Libraries are described by libname and location."
            "Books are described by title and pages. "
            "Authors are described by authname. "
            "Patrons are described by patname and patweight. "
            "A library can hold many books. "
            "The book can appear in many libraries."
        )
    },
    {
    "level": "multi_sentence",
    "input": (
        "A college contains departments, classes, students, teachers, subjects, and results. "
        "Departments are described by dept_id and dept_name. "
        "Classes are described by class_id, class_name, and semester. "
        "Students are described by student_id, student_name, date_of_birth, and email. "
        "Teachers are described by teacher_id, teacher_name, and specialization. "
        "Subjects are described by subject_id, subject_name, and credits. "
        "Results are described by result_id, marks_obtained, grade, and status. "
        "A department can offer many classes, and a class belongs to one department. "
        "A class can have many students, and a student can enroll in many classes. "
        "A teacher can teach many subjects, and a subject can be taught by many teachers. "
        "A class can study many subjects, and a subject can be assigned to many classes. "
        "Students take examinations for subjects. "
        "For each student and subject combination, a result is recorded containing marks, grade, and pass/fail status. "
        "A student can have many results, and a subject can have results for many students."
    )
}
]
