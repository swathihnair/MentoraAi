import os
import re
import uuid
from typing import List, Tuple

GRADE_POINTS = {
    "S": 10.0,
    "A+": 9.0,
    "A": 8.5,
    "B+": 8.0,
    "B": 7.5,
    "C+": 7.0,
    "C": 6.5,
    "D": 6.0,
    "P": 5.5,
    "F": 0.0,
    "FE": 0.0,
}

GRADE_MARKS = {
    "S": 90,
    "A+": 85,
    "A": 80,
    "B+": 75,
    "B": 70,
    "C+": 65,
    "C": 60,
    "D": 55,
    "P": 50,
}

FAILED_GRADES = {"F", "FE", "AB", "I", "WH", "W"}
COURSE_CODE_RE = re.compile(r"(?=([A-Z]{2,5}\d{3,5}[A-Z]?)(?!\d))")
GRADE_RE = re.compile(
    r"(?<![A-Z0-9])(?:A\+|B\+|C\+|FE|AB|WH|S|A|B|C|D|P|F|I|W)(?![A-Z0-9])",
    re.I,
)


def find_course_code(line: str):
    candidates = []
    for match in COURSE_CODE_RE.finditer(line.upper()):
        code = match.group(1)
        prefix_length = len(re.match(r"[A-Z]+", code).group(0))
        candidates.append((match.start(), match.start() + len(code), code, prefix_length))

    if not candidates:
        return None

    preferred_lengths = (3, 4, 2, 5)
    for prefix_length in preferred_lengths:
        matching = [candidate for candidate in candidates if candidate[3] == prefix_length]
        if matching:
            start, end, code, _ = matching[-1]
            return start, end, code
    return None


def extract_text_from_pdf(file_bytes: bytes) -> Tuple[str, List[str]]:
    warnings: List[str] = []
    try:
        from io import BytesIO
        from pypdf import PdfReader

        reader = PdfReader(BytesIO(file_bytes))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
        if text.strip():
            return text, warnings
        warnings.append("The PDF has no selectable text.")
    except Exception as exc:
        warnings.append(f"Selectable-text extraction failed: {exc}")

    try:
        from pdf2image import convert_from_bytes
        import pytesseract

        images = convert_from_bytes(file_bytes, dpi=200)
        text = "\n".join(pytesseract.image_to_string(image) for image in images)
        if text.strip():
            warnings.append("Text was obtained using OCR. Please verify every extracted field.")
            return text, warnings
        warnings.append("OCR did not return readable text.")
    except Exception as exc:
        warnings.append(f"OCR unavailable or failed: {exc}")

    return "", warnings


def parse_grade_card(text: str) -> dict:
    warnings: List[str] = []
    clean_lines = [re.sub(r"\s+", " ", line).strip() for line in text.splitlines()]
    clean_lines = [line for line in clean_lines if line]

    sgpa = None
    sgpa_match = re.search(r"\bSGPA\b\s*[:\-]?\s*(\d+(?:\.\d+)?)", text, re.I)
    if sgpa_match:
        candidate = float(sgpa_match.group(1))
        sgpa = candidate if 0 <= candidate <= 10 else None
    if sgpa is None:
        warnings.append("SGPA could not be extracted; verify it manually.")

    total_credits = None
    credit_match = re.search(
        r"(?:TOTAL\s*CREDITS?(?:\s+(?:EARNED|IN\s+THE\s+SEMESTER))?|CREDITS?\s*(?:REGISTERED|TOTAL))\s*[:\-]?\s*(\d+(?:\.\d+)?)",
        text,
        re.I,
    )
    if credit_match:
        candidate = float(credit_match.group(1))
        total_credits = candidate if candidate >= 0 else None
    if total_credits is None:
        warnings.append("Total semester credits could not be extracted; verify them manually.")

    courses = []
    for line in clean_lines:
        code_span = find_course_code(line)
        if not code_span:
            continue
        code_start, code_end, course_code = code_span

        grade_matches = list(GRADE_RE.finditer(line))
        if not grade_matches:
            continue
        grades_after_code = [match for match in grade_matches if match.start() >= code_end]
        grade_match = grades_after_code[0] if grades_after_code else grade_matches[-1]
        grade = grade_match.group(0).upper().replace(" ", "")
        if grade not in set(GRADE_POINTS) | {"AB", "I", "WH", "W"}:
            continue

        after_grade = line[grade_match.end():]
        after_numbers = re.findall(r"\b(\d+(?:\.\d+)?)\b", after_grade)
        credits = next(
            (float(value) for value in after_numbers if 0 <= float(value) <= 20),
            None,
        )
        if credits is None:
            before_grade = line[:grade_match.start()]
            before_numbers = re.findall(r"\b(\d+(?:\.\d+)?)\b", before_grade)
            before_credits = [float(value) for value in before_numbers if 0 <= float(value) <= 20]
            if before_credits:
                credits = before_credits[-1]

        subject_portion = line[:code_start].strip(" -|:;/")
        subject_portion = re.sub(
            r"\s+(?:A\+|B\+|C\+|FE|AB|WH|S|A|B|C|D|P|F|I|W)(?![A-Z0-9])\s*$",
            "",
            subject_portion,
            flags=re.I,
        ).strip(" -|:;/")
        if not subject_portion:
            subject_portion = line[code_end:grade_match.start()].strip(" -|:;/")
        if not subject_portion:
            subject_portion = f"Course {course_code}"

        if credits is None:
            warnings.append(f"Credits could not be extracted for {subject_portion}; enter them manually.")
            continue

        courses.append({
            "course_code": course_code,
            "subject_name": subject_portion,
            "credits": credits,
            "awarded_grade": grade,
            "is_supplementary": "supplementary" in line.lower(),
            "is_repeated": "repeat" in line.lower(),
            "attempt_number": 2 if "repeat" in line.lower() or "supplementary" in line.lower() else 1,
        })

    if not courses:
        warnings.append("No course rows could be detected. Review the PDF and enter subjects manually.")

    unique_courses = []
    seen = set()
    for course in courses:
        key = (course["course_code"] or "", course["subject_name"].lower())
        if key not in seen:
            seen.add(key)
            unique_courses.append(course)

    return {
        "sgpa": sgpa,
        "total_credits": total_credits,
        "courses": unique_courses,
        "warnings": warnings,
    }


def save_upload_file(user_id, file_name: str, file_bytes: bytes) -> tuple[str, str]:
    extension = os.path.splitext(file_name)[1].lower()
    if extension != ".pdf":
        raise ValueError("Only PDF grade cards are supported.")
    directory = os.path.abspath(os.path.join("uploads", "academic", str(user_id)))
    os.makedirs(directory, exist_ok=True)
    stored_name = f"{uuid.uuid4().hex}.pdf"
    path = os.path.join(directory, stored_name)
    with open(path, "wb") as output:
        output.write(file_bytes)
    return path, stored_name


def grade_point(grade: str) -> float:
    return GRADE_POINTS.get(grade.upper(), 0.0)


def course_status(grade: str) -> str:
    normalized = grade.upper()
    if normalized in FAILED_GRADES:
        return "failed" if normalized in {"F", "FE", "AB"} else "incomplete"
    return "passed"


def calculate_academic_dashboard(cards: List) -> dict:
    semester_cards = []
    semester_totals = []
    completed_credits = 0.0
    credit_points = 0.0
    incomplete_reasons = []

    card_by_semester = {card.semester: card for card in cards if card.verified}

    latest_attempt_by_course = {}
    for card in cards:
        if not card.verified:
            continue
        courses = card.courses if hasattr(card, "courses") else []
        for course in courses:
            key = (course.course_code or "").strip().upper()
            if not key:
                key = course.subject_name.strip().lower()
            attempt_key = (course.attempt_number, card.semester)
            existing = latest_attempt_by_course.get(key)
            if existing is None or attempt_key > existing[0]:
                latest_attempt_by_course[key] = (attempt_key, course)

    for semester in range(1, 9):
        card = card_by_semester.get(semester)
        if not card:
            semester_cards.append({
                "semester": semester,
                "status": "pending",
                "sgpa": None,
                "total_credits": None,
                "grade_card_id": None,
            })
            continue

        courses = card.courses if hasattr(card, "courses") else []
        semester_credit = sum(course.credits for course in courses if course.credits > 0)
        semester_points = sum(
            course.credits * course.grade_point
            for course in courses
            if course.credits > 0
        )
        uncleared_failed_courses = []
        for course in courses:
            if course.course_status == "passed":
                continue
            key = (course.course_code or "").strip().upper()
            if not key:
                key = course.subject_name.strip().lower()
            latest = latest_attempt_by_course.get(key)
            if latest is None or latest[1].course_status != "passed":
                uncleared_failed_courses.append(course.subject_name)

        sgpa = round(semester_points / semester_credit, 2) if semester_credit > 0 else None
        if uncleared_failed_courses:
            incomplete_reasons.append(
                f"S{semester}: failed/incomplete course(s): {', '.join(uncleared_failed_courses)}"
            )
            semester_status = "incomplete"
        else:
            semester_status = "verified"

        semester_cards.append({
            "semester": semester,
            "status": semester_status,
            "sgpa": sgpa,
            "total_credits": card.total_credits if card.total_credits is not None else semester_credit,
            "grade_card_id": card.id,
        })
        if sgpa is not None:
            semester_totals.append({
                "semester": f"S{semester}",
                "sgpa": sgpa,
                "credits": card.total_credits if card.total_credits is not None else semester_credit,
            })

    completed_credits = sum(
        course.credits
        for _, course in latest_attempt_by_course.values()
        if course.course_status == "passed"
        and course.credits > 0
    )
    cgpa_credits = sum(
        course.credits
        for _, course in latest_attempt_by_course.values()
        if course.credits > 0
    )
    credit_points = sum(
        course.credits * course.grade_point
        for _, course in latest_attempt_by_course.values()
        if course.credits > 0
    )
    current_cgpa = round(credit_points / cgpa_credits, 2) if cgpa_credits > 0 else None
    if incomplete_reasons:
        incomplete_reason = "; ".join(incomplete_reasons)
        is_official = False
    else:
        incomplete_reason = None
        is_official = current_cgpa is not None

    return {
        "semester_cards": semester_cards,
        "completed_credits": round(completed_credits, 2),
        "cgpa_credits": round(cgpa_credits, 2),
        "credit_points": round(credit_points, 2),
        "current_cgpa": current_cgpa,
        "is_official": is_official,
        "incomplete_reason": incomplete_reason,
        "semesters": semester_totals,
    }


def recommend_subject_grades(subjects: List[dict], required_sgpa: float) -> List[dict]:
    if not subjects:
        return []

    grades = ["P", "D", "C", "C+", "B", "B+", "A", "A+", "S"]
    total_credits = sum(subject["credits"] for subject in subjects)
    target_points_tenths = round(required_sgpa * total_credits * 10)

    dp = {0: []}
    for subject in subjects:
        next_dp = {}
        credits_tenths = round(subject["credits"] * 10)
        for current_points, choices in dp.items():
            for grade in grades:
                points = credits_tenths * GRADE_POINTS[grade]
                new_key = round(current_points + points)
                if new_key not in next_dp:
                    next_dp[new_key] = choices + [grade]
        dp = next_dp

    feasible = [points for points in dp if points >= target_points_tenths]
    if feasible:
        chosen_points = min(feasible)
        choices = dp[chosen_points]
    else:
        chosen_points = max(dp)
        choices = dp[chosen_points]

    if len(set(choices)) == 1 and len(subjects) > 1:
        target_points = round(required_sgpa * total_credits * 10)
        for i in range(len(subjects)):
            for j in range(i + 1, len(subjects)):
                for lower_grade in grades:
                    for higher_grade in grades:
                        candidate = choices.copy()
                        candidate[i] = lower_grade
                        candidate[j] = higher_grade
                        candidate_points = sum(
                            round(subject["credits"] * 10) * GRADE_POINTS[grade]
                            for subject, grade in zip(subjects, candidate)
                        )
                        if candidate_points >= target_points and len(set(candidate)) > 1:
                            choices = candidate
                            break
                    if len(set(choices)) > 1:
                        break
                if len(set(choices)) > 1:
                    break

    recommendations = []
    for subject, grade in zip(subjects, choices):
        recommendations.append({
            "subject_name": subject["subject_name"],
            "course_code": subject.get("course_code"),
            "credits": subject["credits"],
            "recommended_grade": grade,
            "grade_point": GRADE_POINTS[grade],
            "minimum_marks": GRADE_MARKS[grade],
        })
    return recommendations
