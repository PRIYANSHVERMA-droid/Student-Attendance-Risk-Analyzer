"""
Calendar and CSV data loading helpers for the Student Attendance Risk Analyzer.
Uses only basic Python standard library modules (csv, datetime, os).
"""

import csv
import datetime
import os


# Resolve folder paths relative to this file so the program works from anywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

# Bennett University Odd Semester 2026-27 (UG Freshman regular teaching span)
SEMESTER_START = datetime.date(2026, 8, 14)
SEMESTER_END = datetime.date(2026, 12, 3)

# Working weekdays at Bennett University (Monday to Friday)
WEEKDAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")


def load_subjects():
    """Load subject details from data/subjects.csv into a list of dictionaries."""
    subjects_path = os.path.join(DATA_DIR, "subjects.csv")
    subjects = []

    with open(subjects_path, mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            subjects.append({
                "code": row["code"].strip(),
                "name": row["name"].strip(),
                "short_name": row["short_name"].strip(),
                "credits": int(row["credits"].strip()),
                "faculty": row["faculty"].strip(),
            })

    return subjects


def load_timetable():
    """Load weekly timetable slots from data/timetable.csv into a list of dictionaries."""
    timetable_path = os.path.join(DATA_DIR, "timetable.csv")
    timetable = []

    with open(timetable_path, mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            timetable.append({
                "day": row["day"].strip(),
                "time_slot": row["time_slot"].strip(),
                "code": row["code"].strip(),
                "class_type": row["class_type"].strip(),
                "room": row["room"].strip(),
                "faculty": row["faculty"].strip(),
            })

    return timetable


def load_calendar():
    """
    Load Bennett University academic calendar events from data/academic_calendar.csv.
    Returns (events_list, non_teaching_dates_set).
    """
    calendar_path = os.path.join(DATA_DIR, "academic_calendar.csv")
    events = []
    non_teaching_dates = set()

    with open(calendar_path, mode="r", encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            date_str = row["date"].strip()
            teaching_flag = row["is_teaching_day"].strip()
            events.append({
                "date": date_str,
                "day": row["day"].strip(),
                "category": row["category"].strip(),
                "is_teaching_day": teaching_flag,
                "event": row["event"].strip(),
            })
            if teaching_flag.lower() == "no":
                non_teaching_dates.add(date_str)

    return events, non_teaching_dates


def load_attendance():
    """Load current subject-wise attendance counts from data/attendance.csv."""
    attendance_path = os.path.join(DATA_DIR, "attendance.csv")
    attendance = {}

    try:
        with open(attendance_path, mode="r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            for row in reader:
                code = (row.get("code") or "").strip()
                if not code:
                    continue
                attendance[code] = {
                    "conducted": int(row["conducted"].strip()),
                    "attended": int(row["attended"].strip()),
                }
    except FileNotFoundError:
        return {}

    return attendance


def save_attendance(attendance, subjects):
    """Save subject-wise attendance records back to data/attendance.csv."""
    attendance_path = os.path.join(DATA_DIR, "attendance.csv")

    with open(attendance_path, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["code", "conducted", "attended"])
        for subject in subjects:
            code = subject["code"]
            record = attendance.get(code, {"conducted": 0, "attended": 0})
            writer.writerow([code, record["conducted"], record["attended"]])


def clear_attendance():
    """Clear all attendance rows from data/attendance.csv, leaving only the header."""
    attendance_path = os.path.join(DATA_DIR, "attendance.csv")

    with open(attendance_path, mode="w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["code", "conducted", "attended"])


def get_weekly_counts(timetable):
    """Count how many classes each subject has in one normal week."""
    weekly_counts = {}
    for slot in timetable:
        code = slot["code"]
        weekly_counts[code] = weekly_counts.get(code, 0) + 1
    return weekly_counts


def is_teaching_day(check_date, non_teaching_dates):
    """Return True if check_date is a regular teaching weekday in the semester."""
    if check_date < SEMESTER_START or check_date > SEMESTER_END:
        return False

    # Python weekday(): Monday=0 ... Friday=4, Saturday=5, Sunday=6
    if check_date.weekday() >= 5:
        return False

    date_str = check_date.strftime("%Y-%m-%d")
    if date_str in non_teaching_dates:
        return False

    return True


def count_classes_in_range(start_date, end_date, timetable, subjects, non_teaching_dates):
    """
    Count teaching days and scheduled classes per subject between start_date and end_date.
    Both start_date and end_date are inclusive.
    Returns (teaching_days, subject_counts_dict).
    """
    subject_counts = {}
    for subject in subjects:
        subject_counts[subject["code"]] = 0

    if start_date > end_date:
        return 0, subject_counts

    # Group timetable codes by weekday name for fast lookup while looping over dates
    day_classes = {}
    for day_name in WEEKDAYS:
        day_classes[day_name] = []
    for slot in timetable:
        day_name = slot["day"]
        if day_name in day_classes:
            day_classes[day_name].append(slot["code"])

    teaching_days = 0
    current_date = start_date
    one_day = datetime.timedelta(days=1)

    while current_date <= end_date:
        if is_teaching_day(current_date, non_teaching_dates):
            teaching_days += 1
            day_name = WEEKDAYS[current_date.weekday()]
            for code in day_classes[day_name]:
                if code in subject_counts:
                    subject_counts[code] += 1
        current_date += one_day

    return teaching_days, subject_counts


def get_remaining_classes(analysis_date, timetable, subjects, non_teaching_dates):
    """
    Count remaining teaching days and classes strictly after analysis_date
    up to SEMESTER_END.
    """
    next_day = analysis_date + datetime.timedelta(days=1)
    if next_day < SEMESTER_START:
        start_date = SEMESTER_START
    else:
        start_date = next_day

    if start_date > SEMESTER_END:
        empty_counts = {}
        for subject in subjects:
            empty_counts[subject["code"]] = 0
        return 0, empty_counts

    return count_classes_in_range(start_date, SEMESTER_END, timetable, subjects, non_teaching_dates)


def get_total_semester_classes(timetable, subjects, non_teaching_dates):
    """Count total teaching days and classes across the full Odd Semester."""
    return count_classes_in_range(SEMESTER_START, SEMESTER_END, timetable, subjects, non_teaching_dates)


def get_default_analysis_date():
    """Return today's date if inside the semester, otherwise 23-11-2026."""
    today = datetime.date.today()
    if SEMESTER_START <= today <= SEMESTER_END:
        return today
    return datetime.date(2026, 11, 23)


def parse_date_dmy(date_text):
    """Parse a DD-MM-YYYY date string into a datetime.date object."""
    cleaned = date_text.strip()
    parsed = datetime.datetime.strptime(cleaned, "%d-%m-%Y")
    return parsed.date()
