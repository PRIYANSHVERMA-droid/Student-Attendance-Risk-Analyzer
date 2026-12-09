"""
Student Attendance Risk Analyzer - Bennett University (BTech CSE Semester 1)
Course: 2026CSAE100 (Computational Thinking and Programming)

Simple, menu-driven Python program using only beginner-friendly concepts:
variables, conditionals, loops, lists, tuples, sets, dictionaries,
functions, CSV/TXT file handling, and exception handling.
"""

import os

import calendar_helper as ch
import calculations as calc


LINE_WIDTH = 98


def get_int_input(prompt, min_val=0, max_val=None):
    """Ask the user for an integer until valid input is entered."""
    while True:
        raw = input(prompt).strip()
        try:
            value = int(raw)
        except ValueError:
            print("  [!] Please enter a valid whole number.")
            continue

        if value < min_val:
            print(f"  [!] Number must be at least {min_val}.")
            continue
        if max_val is not None and value > max_val:
            print(f"  [!] Number must be at most {max_val}.")
            continue
        return value


def get_float_input(prompt, min_val=1.0, max_val=100.0, default=None):
    """Ask the user for a decimal number until valid input is entered."""
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default

        try:
            value = float(raw)
        except ValueError:
            print("  [!] Please enter a valid number (for example: 75 or 80.5).")
            continue

        if value < min_val or value > max_val:
            print(f"  [!] Value must be between {min_val} and {max_val}.")
            continue
        return value


def format_must_attend(must_attend, remaining):
    """Format MustAtt value neatly for tables."""
    if must_attend == -1:
        return f"ALL({remaining})*"
    return str(must_attend)


def format_recover_now(recover_now):
    """Format consecutive recovery count neatly for tables."""
    if recover_now == -1:
        return "N/A"
    return str(recover_now)


def format_dmy(date_obj):
    """Format a datetime.date object as DD-MM-YYYY."""
    return date_obj.strftime("%d-%m-%Y")


def format_ymd_to_dmy(ymd_text):
    """Convert YYYY-MM-DD text into DD-MM-YYYY text."""
    parts = ymd_text.split("-")
    if len(parts) == 3:
        return f"{parts[2]}-{parts[1]}-{parts[0]}"
    return ymd_text


def choose_subject(subjects, allow_overall=False):
    """Display numbered subjects and return the selected subject dict (or None for Overall)."""
    print("\nSelect a Subject:")
    for index, subject in enumerate(subjects, start=1):
        print(f"  {index}. {subject['code']} - {subject['name']}")

    max_choice = len(subjects)
    if allow_overall:
        overall_choice = len(subjects) + 1
        print(f"  {overall_choice}. OVERALL - All Subjects Combined")
        max_choice = overall_choice

    choice = get_int_input(f"Enter choice (1-{max_choice}): ", 1, max_choice)
    if allow_overall and choice == len(subjects) + 1:
        return None
    return subjects[choice - 1]


def build_dashboard_lines(results, overall, analysis_date, remaining_days, target, calendar_events):
    """Build lines for the Attendance Dashboard and Bennett University alerts."""
    lines = []
    sep_eq = "=" * LINE_WIDTH
    sep_dash = "-" * LINE_WIDTH

    lines.append(sep_eq)
    lines.append(" BENNETT UNIVERSITY - STUDENT ATTENDANCE RISK ANALYZER")
    lines.append(" BTech CSE | Semester 1 (Odd Sem AY 2026-27) | Course: 2026CSAE100")
    lines.append(sep_eq)

    day_name = analysis_date.strftime("%A")
    lines.append(
        f" Analysis Date : {format_dmy(analysis_date)} ({day_name})   |   "
        f"Target Criteria : {target:.1f}%"
    )
    lines.append(
        f" Semester Span : {format_dmy(ch.SEMESTER_START)} to {format_dmy(ch.SEMESTER_END)}"
    )
    lines.append(
        f" Remaining     : {remaining_days} teaching day(s) left "
        f"({overall['remaining']} total classes)"
    )
    lines.append(sep_dash)
    lines.append(
        f"{'Code':<11} | {'Subject':<21} | {'Att/Cond':<8} | {'Miss':>4} | "
        f"{'Curr %':>6} | {'Rem':>3} | {'CanLeave':>8} | {'MustAtt':>8} | {'Status':<10}"
    )
    lines.append(sep_dash)

    has_impossible = False
    for item in results:
        att_cond = f"{item['attended']}/{item['conducted']}"
        must_str = format_must_attend(item["must_attend"], item["remaining"])
        if item["must_attend"] == -1:
            has_impossible = True

        lines.append(
            f"{item['code']:<11} | {item['short_name']:<21} | {att_cond:<8} | "
            f"{item['missed']:>4} | {item['current_pct']:>5.1f}% | {item['remaining']:>3} | "
            f"{item['can_leave']:>8} | {must_str:>8} | {item['status']:<10}"
        )

    lines.append(sep_dash)
    ov_att_cond = f"{overall['attended']}/{overall['conducted']}"
    ov_must_str = format_must_attend(overall["must_attend"], overall["remaining"])
    if overall["must_attend"] == -1:
        has_impossible = True

    lines.append(
        f"{overall['code']:<11} | {overall['short_name']:<21} | {ov_att_cond:<8} | "
        f"{overall['missed']:>4} | {overall['current_pct']:>5.1f}% | {overall['remaining']:>3} | "
        f"{overall['can_leave']:>8} | {ov_must_str:>8} | {overall['status']:<10}"
    )
    lines.append(sep_eq)

    if has_impossible:
        lines.append(
            f" * Note: ALL(rem)* means even attending every remaining class stays below {target:.1f}%."
        )

    lines.append("")
    lines.append(" BENNETT UNIVERSITY ALERTS & KEY DEADLINES:")
    any_risk_alert = False

    for item in results:
        if item["status"] == "DEBAR RISK":
            any_risk_alert = True
            extra = item["extra_needed"]
            extra_note = f"needs {extra} extra/remedial class(es) or condonation" if extra > 0 else "apply for condonation"
            lines.append(
                f"  [!] DEBAR RISK - {item['code']} ({item['short_name']}): "
                f"Max possible is {item['max_possible_pct']:.1f}% ({extra_note})."
            )
        elif item["status"] == "AT RISK":
            any_risk_alert = True
            lines.append(
                f"  [!] ATTENTION  - {item['code']} ({item['short_name']}): "
                f"Must attend {item['must_attend']} of {item['remaining']} remaining classes."
            )

    if not any_risk_alert:
        if overall["conducted"] == 0:
            lines.append("  [i] No conducted classes recorded yet. Use Option 10 anytime to enter attendance.")
        else:
            lines.append(f"  [OK] All subjects can currently finish at or above {target:.1f}%!")

    # Show upcoming calendar milestones/holidays/deadlines from analysis_date onward
    analysis_ymd = analysis_date.strftime("%Y-%m-%d")
    shown_events = 0
    for ev in calendar_events:
        if ev["date"] >= analysis_ymd and ev["category"] in ("Holiday", "Deadline", "Milestone"):
            lines.append(
                f"  - {format_ymd_to_dmy(ev['date'])} ({ev['category']}): {ev['event']}"
            )
            shown_events += 1
            if shown_events >= 6:
                break

    if shown_events == 0:
        lines.append("  - 30-11-2026 (Deadline): Last Date to Apply for Attendance Condonation")
        lines.append("  - 03-12-2026 (Milestone): Last Teaching Day For All Students")
        lines.append("  - 04-12-2026 (Deadline): Debarred List Published & Remedial/Extra Classes Start")

    return lines


def build_detailed_table_lines(results, target):
    """Build lines showing Safe-Skip, Recovery, and Future Projections per subject."""
    lines = []
    sep_eq = "=" * LINE_WIDTH
    sep_dash = "-" * LINE_WIDTH

    lines.append(sep_eq)
    lines.append(f" DETAILED SAFE-SKIP, RECOVERY & FUTURE PROJECTIONS (Target: {target:.1f}%)")
    lines.append(sep_eq)
    lines.append(
        f"{'Code':<11} | {'Now Skip':>8} | {'Now Need':>8} | {'Sem Max%':>8} | "
        f"{'100% Rem':>8} | {'75% Rem':>8} | {'0% Rem':>8}"
    )
    lines.append(sep_dash)

    ranked = calc.rank_subjects_by_urgency(results)
    for item in ranked:
        _, pct_100 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 100
        )
        _, pct_75 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 75
        )
        _, pct_0 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 0
        )
        rec_str = format_recover_now(item["recover_now"])
        lines.append(
            f"{item['code']:<11} | {item['safe_skip_now']:>8} | {rec_str:>8} | "
            f"{item['max_possible_pct']:>7.1f}% | {pct_100:>7.1f}% | "
            f"{pct_75:>7.1f}% | {pct_0:>7.1f}%"
        )

    return lines


def build_priority_lines(results, target):
    """Build lines ranking subjects from highest urgency to safest."""
    lines = []
    sep_eq = "=" * LINE_WIDTH
    lines.append(sep_eq)
    lines.append(" SUBJECT PRIORITY RANKING (MOST URGENT FIRST)")
    lines.append(sep_eq)

    ranked = calc.rank_subjects_by_urgency(results)
    for idx, item in enumerate(ranked, start=1):
        advice = calc.get_subject_advice(item, target)
        lines.append(
            f" #{idx}. {item['code']} ({item['name']}) - "
            f"{item['current_pct']:.1f}% [{item['status']}]"
        )
        lines.append(f"     Advice: {advice}")

    return lines


def build_scenario_lines(results, target):
    """Build lines comparing 100%, 85%, 75%, and 50% attendance scenarios."""
    lines = []
    sep_eq = "=" * LINE_WIDTH
    lines.append(sep_eq)
    lines.append(" SCENARIO COMPARISON (OVERALL SEMESTER PROJECTION)")
    lines.append(sep_eq)

    comparisons = calc.compare_scenarios(results, target)
    for plan in comparisons:
        ov_pair = f"({plan['overall_attended']}/{plan['overall_conducted']})"
        if plan["at_risk_codes"]:
            risk_text = ", ".join(plan["at_risk_codes"])
        else:
            risk_text = "None"

        lines.append(
            f" - {plan['label']:<27} : Overall {plan['overall_pct']:5.1f}% {ov_pair:<10} | "
            f"Safe: {plan['safe_count']}/{plan['total_subjects']} | At-Risk: {risk_text}"
        )

    lines.append(sep_eq)
    return lines


def show_dashboard(results, overall, analysis_date, remaining_days, target, calendar_events):
    """Option 1: Print the Attendance Dashboard."""
    lines = build_dashboard_lines(
        results, overall, analysis_date, remaining_days, target, calendar_events
    )
    print("\n" + "\n".join(lines))


def show_timetable_and_subjects(subjects, timetable, non_teaching_dates):
    """Option 2: Display all subjects, weekly class counts, and Mon-Fri timetable."""
    weekly_counts = ch.get_weekly_counts(timetable)
    sem_days, sem_counts = ch.get_total_semester_classes(timetable, subjects, non_teaching_dates)

    print("\n" + "=" * LINE_WIDTH)
    print(" BTech CSE SEMESTER 1 - SUBJECTS & CLASS COUNTS")
    print("=" * LINE_WIDTH)
    print(f"{'Code':<11} | {'Subject Name':<52} | {'Cr':>2} | {'Weekly':>6} | {'Full Sem':>8}")
    print("-" * LINE_WIDTH)

    total_credits = 0
    total_weekly = 0
    total_sem = 0

    for subj in subjects:
        code = subj["code"]
        wk = weekly_counts.get(code, 0)
        sem_c = sem_counts.get(code, 0)
        total_credits += subj["credits"]
        total_weekly += wk
        total_sem += sem_c
        print(
            f"{code:<11} | {subj['name']:<52} | {subj['credits']:>2} | "
            f"{wk:>6} | {sem_c:>8}"
        )

    print("-" * LINE_WIDTH)
    subject_label = f"{len(subjects)} Subjects ({sem_days} regular teaching days)"
    print(
        f"{'TOTAL':<11} | {subject_label:<52} | "
        f"{total_credits:>2} | {total_weekly:>6} | {total_sem:>8}"
    )

    print("\n" + "=" * LINE_WIDTH)
    print(" WEEKLY TIMETABLE (MONDAY TO FRIDAY)")
    print("=" * LINE_WIDTH)

    for day_name in ch.WEEKDAYS:
        day_slots = []
        for slot in timetable:
            if slot["day"] == day_name:
                day_slots.append(slot)

        print(f"\n {day_name.upper()} ({len(day_slots)} classes):")
        for slot in day_slots:
            print(
                f"   {slot['time_slot']} | {slot['code']:<11} | "
                f"{slot['class_type']:<9} | Room: {slot['room']:<14} | {slot['faculty']}"
            )


def show_academic_calendar(calendar_events, non_teaching_dates, analysis_date, timetable, subjects):
    """Option 3: Display Bennett University Odd Semester 2026-27 Academic Calendar."""
    total_days, _ = ch.get_total_semester_classes(timetable, subjects, non_teaching_dates)
    completed_days, _ = ch.count_classes_in_range(
        ch.SEMESTER_START, analysis_date, timetable, subjects, non_teaching_dates
    )
    remaining_days, _ = ch.get_remaining_classes(
        analysis_date, timetable, subjects, non_teaching_dates
    )

    print("\n" + "=" * LINE_WIDTH)
    print(" BENNETT UNIVERSITY ACADEMIC CALENDAR - ODD SEMESTER 2026-27")
    print("=" * LINE_WIDTH)
    print(f" Semester Teaching Span : {format_dmy(ch.SEMESTER_START)} to {format_dmy(ch.SEMESTER_END)}")
    print(f" Total Teaching Days    : {total_days} (excluding weekends, holidays & mid-term week)")
    print(f" Analysis Date          : {format_dmy(analysis_date)} ({analysis_date.strftime('%A')})")
    print(f" Days Completed / Left  : {completed_days} completed  |  {remaining_days} remaining")
    print("-" * LINE_WIDTH)
    print(f"{'Date':<10} | {'Day':<9} | {'Category':<9} | {'Teach?':<6} | {'Event'}")
    print("-" * LINE_WIDTH)

    for ev in calendar_events:
        print(
            f"{format_ymd_to_dmy(ev['date']):<10} | {ev['day']:<9} | "
            f"{ev['category']:<9} | {ev['is_teaching_day']:<6} | {ev['event']}"
        )


def run_safe_skip_calculator(results, subjects, target):
    """Option 4: Show safe-skip limits (both semester-end and consecutive right now)."""
    print("\n" + "=" * LINE_WIDTH)
    print(f" SAFE-SKIP CALCULATOR (Target Criteria: {target:.1f}%)")
    print("=" * LINE_WIDTH)
    print(
        f"{'Code':<11} | {'Subject':<21} | {'Att/Cond':<8} | {'Curr %':>6} | "
        f"{'Rem':>3} | {'Can Leave (Sem)':>15} | {'Skip Now (Consec)':>17}"
    )
    print("-" * LINE_WIDTH)

    for item in results:
        att_cond = f"{item['attended']}/{item['conducted']}"
        print(
            f"{item['code']:<11} | {item['short_name']:<21} | {att_cond:<8} | "
            f"{item['current_pct']:>5.1f}% | {item['remaining']:>3} | "
            f"{item['can_leave']:>15} | {item['safe_skip_now']:>17}"
        )

    print("-" * LINE_WIDTH)
    print(" - 'Can Leave (Sem)'  : Total remaining classes you can miss if you attend the rest.")
    print(" - 'Skip Now (Consec)': Consecutive classes you can skip immediately without dropping < target.")

    print("\nWant a detailed explanation for one subject? (0 to return)")
    choice = get_int_input(f"Enter subject number (1-{len(subjects)}) or 0: ", 0, len(subjects))
    if choice == 0:
        return

    item = results[choice - 1]
    print(f"\n Details for {item['code']} ({item['name']}):")
    print(f"  Current Attendance        : {item['attended']}/{item['conducted']} ({item['current_pct']:.1f}%)")
    print(f"  Remaining Scheduled       : {item['remaining']} class(es)")
    print(f"  Consecutive Skips Now     : {item['safe_skip_now']} class(es)")
    print(f"  Max Can Leave by Sem End  : {item['can_leave']} class(es)")
    print(f"  Minimum Must Attend       : {format_must_attend(item['must_attend'], item['remaining'])}")
    print(f"  If You Skip All Remaining : {item['min_possible_pct']:.1f}%")


def run_recovery_calculator(results, target):
    """Option 5: Show recovery classes needed right now and before semester end."""
    print("\n" + "=" * LINE_WIDTH)
    print(f" RECOVERY CALCULATOR (Target Criteria: {target:.1f}%)")
    print("=" * LINE_WIDTH)
    print(
        f"{'Code':<11} | {'Subject':<21} | {'Curr %':>6} | {'Recover Now':>11} | "
        f"{'MustAtt/Rem':>11} | {'Max %':>6} | {'Verdict'}"
    )
    print("-" * LINE_WIDTH)

    for item in results:
        rec_now = format_recover_now(item["recover_now"])
        must_rem = f"{format_must_attend(item['must_attend'], item['remaining'])}/{item['remaining']}"

        if item["status"] == "DEBAR RISK":
            extra = item["extra_needed"]
            if extra > 0:
                verdict = f"NOT REACHABLE (Need {extra} extra/condonation)"
            else:
                verdict = "NOT REACHABLE (Apply Condonation)"
        elif item["status"] == "AT RISK":
            verdict = f"REACHABLE (Attend {item['must_attend']} of {item['remaining']})"
        elif item["status"] == "NO DATA":
            verdict = "NO DATA"
        else:
            verdict = "ALREADY ABOVE TARGET"

        print(
            f"{item['code']:<11} | {item['short_name']:<21} | {item['current_pct']:>5.1f}% | "
            f"{rec_now:>11} | {must_rem:>11} | {item['max_possible_pct']:>5.1f}% | {verdict}"
        )


def run_what_if_simulator(results, overall, subjects, target):
    """Option 6: Interactive What-If Simulator for a chosen subject or overall."""
    selected = choose_subject(subjects, allow_overall=True)
    if selected is None:
        item = overall
        label = "OVERALL (All Subjects Weighted)"
    else:
        item = None
        for res in results:
            if res["code"] == selected["code"]:
                item = res
                break
        label = f"{item['code']} - {item['name']}"

    print(f"\nWhat-If Simulator for: {label}")
    print(f"Current Record : {item['attended']}/{item['conducted']} ({item['current_pct']:.1f}%)")
    print(f"Remaining Left : {item['remaining']} class(es)")

    attend_more = get_int_input("How many future classes will you ATTEND? ", 0)
    skip_more = get_int_input("How many future classes will you SKIP?   ", 0)

    sim = calc.simulate_what_if(item["attended"], item["conducted"], attend_more, skip_more, target)

    print("\n--- WHAT-IF RESULT ---")
    print(f" Before : {item['attended']}/{item['conducted']} = {sim['old_pct']:.2f}%")
    print(f" Plan   : Attend +{attend_more}, Skip +{skip_more}")
    print(f" After  : {sim['new_attended']}/{sim['new_conducted']} = {sim['new_pct']:.2f}%")
    print(f" Change : {sim['change']:+.2f}%")
    if sim["meets_target"]:
        print(f" Status : MEETS {target:.1f}% criteria!")
    else:
        print(f" Status : BELOW {target:.1f}% criteria!")


def run_future_predictor(results, target):
    """Option 7: Show end-of-semester projections and allow a custom attendance %."""
    print("\n" + "=" * LINE_WIDTH)
    print(f" FUTURE ATTENDANCE PREDICTOR (Target Criteria: {target:.1f}%)")
    print("=" * LINE_WIDTH)
    print(
        f"{'Code':<11} | {'Subject':<21} | {'Curr %':>6} | {'Rem':>3} | "
        f"{'Best 100%':>9} | {'At 75% Rem':>10} | {'Worst 0%':>8}"
    )
    print("-" * LINE_WIDTH)

    for item in results:
        _, p100 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 100
        )
        _, p75 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 75
        )
        _, p0 = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], 0
        )
        print(
            f"{item['code']:<11} | {item['short_name']:<21} | {item['current_pct']:>5.1f}% | "
            f"{item['remaining']:>3} | {p100:>8.1f}% | {p75:>9.1f}% | {p0:>7.1f}%"
        )

    custom_pct = get_float_input(
        "\nEnter % of remaining classes you plan to attend (0-100): ", 0.0, 100.0
    )

    print(f"\nCustom Projection (Attending {custom_pct:.1f}% of Remaining Classes):")
    print("-" * LINE_WIDTH)
    print(
        f"{'Code':<11} | {'Subject':<21} | {'Exp.Attend':>10} | "
        f"{'Final Att/Cond':>14} | {'Final %':>7} | {'Meets Target?'}"
    )
    print("-" * LINE_WIDTH)

    total_att = 0
    total_cond = 0
    for item in results:
        exp_att, final_pct = calc.project_future_percentage(
            item["attended"], item["conducted"], item["remaining"], custom_pct
        )
        final_att = item["attended"] + exp_att
        final_cond = item["conducted"] + item["remaining"]
        total_att += final_att
        total_cond += final_cond

        meets = "YES" if (final_cond > 0 and final_pct + 1e-9 >= target) else "NO"
        pair = f"{final_att}/{final_cond}"
        print(
            f"{item['code']:<11} | {item['short_name']:<21} | "
            f"{exp_att:>4}/{item['remaining']:<5} | {pair:>14} | {final_pct:>6.1f}% | {meets}"
        )

    ov_pct = calc.calculate_percentage(total_att, total_cond)
    print("-" * LINE_WIDTH)
    print(f"Projected Overall Weighted Attendance: {total_att}/{total_cond} ({ov_pct:.1f}%)")


def show_priority_ranking(results, target):
    """Option 8: Print Subject Priority Ranking."""
    lines = build_priority_lines(results, target)
    print("\n" + "\n".join(lines))


def show_scenario_comparison(results, target):
    """Option 9: Print Scenario Comparison."""
    lines = build_scenario_lines(results, target)
    print("\n" + "\n".join(lines))


def enter_all_attendance(subjects, attendance):
    """Prompt the user to enter Conducted and Attended counts for all subjects."""
    print("\n--- ENTER YOUR CURRENT ATTENDANCE (FROM BENNETT CAMU) ---")
    print("Enter Conducted and Attended classes for each subject.")
    print("(Enter 0 if no classes have been conducted yet for a subject.)")

    for idx, subj in enumerate(subjects, start=1):
        code = subj["code"]
        curr = attendance.get(code, {"conducted": 0, "attended": 0})
        if curr["conducted"] > 0:
            curr_note = f" (Current: {curr['attended']}/{curr['conducted']})"
        else:
            curr_note = ""
        print(f"\n[{idx}/{len(subjects)}] {code} - {subj['name']}{curr_note}")
        conducted = get_int_input("  Conducted classes : ", 0)
        attended = get_int_input(f"  Attended classes (0-{conducted}) : ", 0, conducted)
        attendance[code] = {"conducted": conducted, "attended": attended}

    ch.save_attendance(attendance, subjects)
    print("\nSaved! Your attendance has been stored in data/attendance.csv.")


def prompt_startup_settings():
    """Ask the student for target percentage and analysis date with Enter defaults."""
    default_date = ch.get_default_analysis_date()
    target = get_float_input(
        "Minimum target attendance % (press Enter for 75.0%): ",
        1.0,
        100.0,
        default=75.0,
    )

    while True:
        raw_date = input(
            f"Analysis date DD-MM-YYYY (press Enter for {format_dmy(default_date)}): "
        ).strip()
        if raw_date == "":
            analysis_date = default_date
            break
        try:
            analysis_date = ch.parse_date_dmy(raw_date)
            break
        except ValueError:
            print("  [!] Invalid date. Please use DD-MM-YYYY format (e.g., 24-11-2026).")

    return target, analysis_date


def startup_setup(subjects, attendance):
    """Run first-time or saved-data setup at program startup."""
    print("=" * 62)
    print(" BENNETT UNIVERSITY - STUDENT ATTENDANCE RISK ANALYZER")
    print(" BTech CSE | Semester 1 (Odd Sem AY 2026-27) | Course: 2026CSAE100")
    print("=" * 62)

    has_saved = False
    for subj in subjects:
        if subj["code"] in attendance:
            has_saved = True
            break

    if not has_saved:
        print("\nNo saved attendance found. Let's enter your current attendance!")
        target, analysis_date = prompt_startup_settings()
        enter_all_attendance(subjects, attendance)
        return target, analysis_date

    print("\nSaved attendance found in data/attendance.csv.")
    print("  1. Use saved attendance")
    print("  2. Enter fresh attendance now")
    choice = get_int_input("Enter choice (1-2): ", 1, 2)

    if choice == 2:
        target, analysis_date = prompt_startup_settings()
        enter_all_attendance(subjects, attendance)
        return target, analysis_date

    return 75.0, ch.get_default_analysis_date()


def update_attendance_menu(subjects, attendance, timetable, analysis_date):
    """Option 10: Update attendance records and save to data/attendance.csv."""
    while True:
        print("\n--- UPDATE MY ATTENDANCE RECORDS ---")
        print("  1. Update one subject (Conducted & Attended)")
        print(f"  2. Update all {len(subjects)} subjects one by one")
        print("  3. Mark today's classes Present / Absent (from timetable)")
        print("  4. Clear / Reset all attendance data")
        print("  0. Back to Main Menu")

        sub_choice = get_int_input("Enter choice (0-4): ", 0, 4)
        if sub_choice == 0:
            return

        if sub_choice == 1:
            subj = choose_subject(subjects)
            code = subj["code"]
            curr = attendance.get(code, {"conducted": 0, "attended": 0})
            print(f"\nCurrent {code}: Attended {curr['attended']} out of {curr['conducted']}")
            conducted = get_int_input("Enter total CONDUCTED classes: ", 0)
            attended = get_int_input(
                f"Enter total ATTENDED classes (0-{conducted}): ", 0, conducted
            )
            attendance[code] = {"conducted": conducted, "attended": attended}
            ch.save_attendance(attendance, subjects)
            print(f"Saved! {code} updated to {attended}/{conducted}.")

        elif sub_choice == 2:
            enter_all_attendance(subjects, attendance)

        elif sub_choice == 3:
            weekday_idx = analysis_date.weekday()
            if weekday_idx < 5:
                day_name = ch.WEEKDAYS[weekday_idx]
            else:
                print(f"\n{format_dmy(analysis_date)} is a weekend ({analysis_date.strftime('%A')}).")
                print("Pick a weekday timetable to mark:")
                for idx, name in enumerate(ch.WEEKDAYS, start=1):
                    print(f"  {idx}. {name}")
                day_pick = get_int_input("Enter weekday (1-5): ", 1, 5)
                day_name = ch.WEEKDAYS[day_pick - 1]

            day_slots = []
            for slot in timetable:
                if slot["day"] == day_name:
                    day_slots.append(slot)

            print(f"\nMarking {day_name} classes ({len(day_slots)} slots):")
            print("Enter P (Present), A (Absent), or C (Cancelled / No Class):")

            for slot in day_slots:
                code = slot["code"]
                if code not in attendance:
                    attendance[code] = {"conducted": 0, "attended": 0}

                while True:
                    ans = input(
                        f"  {slot['time_slot']} | {code} ({slot['class_type']}) [P/A/C]: "
                    ).strip().upper()
                    if ans in ("P", "A", "C"):
                        break
                    print("  [!] Please type P, A, or C.")

                if ans == "P":
                    attendance[code]["conducted"] += 1
                    attendance[code]["attended"] += 1
                elif ans == "A":
                    attendance[code]["conducted"] += 1

            ch.save_attendance(attendance, subjects)
            print("Today's attendance saved to data/attendance.csv!")

        elif sub_choice == 4:
            attendance.clear()
            ch.clear_attendance()
            print("All saved attendance data has been cleared from data/attendance.csv.")


def change_settings_menu(target, analysis_date):
    """Option 11: Change target percentage or analysis date."""
    while True:
        print("\n--- SETTINGS ---")
        print(f" Current Target Criteria : {target:.1f}%")
        print(f" Current Analysis Date   : {format_dmy(analysis_date)} ({analysis_date.strftime('%A')})")
        print("  1. Change Target Attendance % (e.g., 75, 80, 85)")
        print("  2. Change Analysis Date (DD-MM-YYYY)")
        print("  3. Reset to Defaults (75.0% and default date)")
        print("  0. Back to Main Menu")

        choice = get_int_input("Enter choice (0-3): ", 0, 3)
        if choice == 0:
            return target, analysis_date

        if choice == 1:
            target = get_float_input("Enter new target percentage (1-100): ", 1.0, 100.0)
            print(f"Target updated to {target:.1f}%.")

        elif choice == 2:
            raw = input("Enter analysis date (DD-MM-YYYY): ").strip()
            try:
                analysis_date = ch.parse_date_dmy(raw)
                print(f"Analysis date updated to {format_dmy(analysis_date)}.")
            except ValueError:
                print("  [!] Invalid date format or date. Please use DD-MM-YYYY (e.g., 23-11-2026).")

        elif choice == 3:
            target = 75.0
            analysis_date = ch.get_default_analysis_date()
            print(f"Reset to Target {target:.1f}% and Date {format_dmy(analysis_date)}.")


def save_full_report(results, overall, analysis_date, remaining_days, target, calendar_events):
    """Option 12: Save the full formatted analysis report to reports/attendance_report.txt."""
    os.makedirs(ch.REPORTS_DIR, exist_ok=True)
    report_path = os.path.join(ch.REPORTS_DIR, "attendance_report.txt")

    all_lines = []
    all_lines.extend(
        build_dashboard_lines(
            results, overall, analysis_date, remaining_days, target, calendar_events
        )
    )
    all_lines.append("")
    all_lines.extend(build_detailed_table_lines(results, target))
    all_lines.append("")
    all_lines.extend(build_priority_lines(results, target))
    all_lines.append("")
    all_lines.extend(build_scenario_lines(results, target))

    with open(report_path, mode="w", encoding="utf-8") as file:
        file.write("\n".join(all_lines) + "\n")

    print(f"\nReport saved successfully to: {report_path}")


def print_menu(target, analysis_date):
    """Display the main menu."""
    print("\n" + "=" * 62)
    print(" BENNETT UNIVERSITY - STUDENT ATTENDANCE RISK ANALYZER")
    print(f" Date: {format_dmy(analysis_date)} ({analysis_date.strftime('%a')}) | Target: {target:.1f}%")
    print("=" * 62)
    print("  1. Attendance Dashboard")
    print("  2. Weekly Timetable & Subjects")
    print("  3. Academic Calendar & Key Dates")
    print("  4. Safe-Skip Calculator (Can Leave)")
    print("  5. Recovery Calculator (Must Attend)")
    print("  6. What-If Simulator")
    print("  7. Future Attendance Predictor")
    print("  8. Subject Priority Ranking")
    print("  9. Scenario Comparison (100% / 85% / 75% / 50%)")
    print(" 10. Update My Attendance Records")
    print(" 11. Change Target % or Analysis Date")
    print(" 12. Save Full Report to TXT File")
    print("  0. Exit")
    print("-" * 62)


def main():
    """Main entry point for the Student Attendance Risk Analyzer."""
    subjects = ch.load_subjects()
    timetable = ch.load_timetable()
    calendar_events, non_teaching_dates = ch.load_calendar()
    attendance = ch.load_attendance()

    try:
        target, analysis_date = startup_setup(subjects, attendance)
    except EOFError:
        print("\nExiting Attendance Risk Analyzer.")
        return

    # Show the attendance dashboard right away after entering/loading attendance
    remaining_days, remaining_counts = ch.get_remaining_classes(
        analysis_date, timetable, subjects, non_teaching_dates
    )
    results = calc.analyze_all_subjects(subjects, attendance, remaining_counts, target)
    overall = calc.calculate_overall(results, target)
    show_dashboard(
        results, overall, analysis_date, remaining_days, target, calendar_events
    )

    while True:
        remaining_days, remaining_counts = ch.get_remaining_classes(
            analysis_date, timetable, subjects, non_teaching_dates
        )
        results = calc.analyze_all_subjects(subjects, attendance, remaining_counts, target)
        overall = calc.calculate_overall(results, target)

        print_menu(target, analysis_date)
        try:
            choice = get_int_input("Enter your choice (0-12): ", 0, 12)
        except EOFError:
            print("\nExiting Attendance Risk Analyzer.")
            break

        if choice == 0:
            print("\nGoodbye! Keep your attendance above 75%!")
            break
        elif choice == 1:
            show_dashboard(
                results, overall, analysis_date, remaining_days, target, calendar_events
            )
        elif choice == 2:
            show_timetable_and_subjects(subjects, timetable, non_teaching_dates)
        elif choice == 3:
            show_academic_calendar(
                calendar_events, non_teaching_dates, analysis_date, timetable, subjects
            )
        elif choice == 4:
            run_safe_skip_calculator(results, subjects, target)
        elif choice == 5:
            run_recovery_calculator(results, target)
        elif choice == 6:
            run_what_if_simulator(results, overall, subjects, target)
        elif choice == 7:
            run_future_predictor(results, target)
        elif choice == 8:
            show_priority_ranking(results, target)
        elif choice == 9:
            show_scenario_comparison(results, target)
        elif choice == 10:
            update_attendance_menu(subjects, attendance, timetable, analysis_date)
        elif choice == 11:
            target, analysis_date = change_settings_menu(target, analysis_date)
        elif choice == 12:
            save_full_report(
                results, overall, analysis_date, remaining_days, target, calendar_events
            )


if __name__ == "__main__":
    main()
