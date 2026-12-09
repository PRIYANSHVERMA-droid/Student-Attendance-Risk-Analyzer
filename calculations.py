"""
Simple attendance calculation, recovery, safe-skip, and scenario functions.
Written using beginner-friendly Python (functions, loops, conditionals, dicts).
"""


def calculate_percentage(attended, conducted):
    """Calculate attendance percentage safely (returns 0.0 when conducted is 0)."""
    if conducted <= 0:
        return 0.0
    return (attended / conducted) * 100.0


def classes_must_attend_semester(attended, conducted, remaining, target=75.0):
    """
    Find the minimum number of remaining classes to attend to finish at >= target%.
    Returns -1 if even attending every remaining class stays below target%.
    """
    final_total = conducted + remaining
    if final_total == 0:
        return 0

    for need in range(0, remaining + 1):
        projected_pct = ((attended + need) / final_total) * 100.0
        if projected_pct + 1e-9 >= target:
            return need

    return -1


def classes_can_leave_semester(attended, conducted, remaining, target=75.0):
    """
    Find how many remaining classes can be missed while still finishing at >= target%.
    Returns 0 if target cannot be reached.
    """
    must_attend = classes_must_attend_semester(attended, conducted, remaining, target)
    if must_attend == -1:
        return 0
    return remaining - must_attend


def shortfall_if_attend_all(attended, conducted, remaining, target=75.0):
    """
    When target cannot be reached in regular remaining classes, find how many
    extra/remedial classes beyond remaining would be needed to reach target%.
    Returns 0 if already reachable, or -1 if target is 100% with prior absences.
    """
    must_attend = classes_must_attend_semester(attended, conducted, remaining, target)
    if must_attend != -1:
        return 0

    max_attended = attended + remaining
    max_conducted = conducted + remaining

    if target >= 100.0:
        if max_attended < max_conducted:
            return -1
        return 0

    extra = 0
    while ((max_attended + extra) / (max_conducted + extra)) * 100.0 + 1e-9 < target:
        extra += 1
    return extra


def safe_skips_now(attended, conducted, target=75.0):
    """
    Find how many consecutive classes can be skipped right now
    without dropping below target%.
    """
    if conducted <= 0 or target <= 0:
        return 0

    current_pct = calculate_percentage(attended, conducted)
    if current_pct + 1e-9 < target:
        return 0

    skips = 0
    while (attended / (conducted + skips + 1)) * 100.0 + 1e-9 >= target:
        skips += 1
    return skips


def consecutive_classes_to_recover(attended, conducted, target=75.0):
    """
    Find how many consecutive classes must be attended starting right now
    to recover back to >= target%.
    Returns -1 if target is 100% and classes were already missed.
    """
    if conducted <= 0:
        return 0

    current_pct = calculate_percentage(attended, conducted)
    if current_pct + 1e-9 >= target:
        return 0

    if target >= 100.0 and attended < conducted:
        return -1

    needed = 0
    while ((attended + needed) / (conducted + needed)) * 100.0 + 1e-9 < target:
        needed += 1
    return needed


def get_status(attended, conducted, remaining, target=75.0):
    """
    Classify attendance health into:
    DEBAR RISK, AT RISK, BORDERLINE, SAFE, or NO DATA.
    """
    if conducted == 0:
        return "NO DATA"

    current_pct = calculate_percentage(attended, conducted)
    max_possible_pct = calculate_percentage(attended + remaining, conducted + remaining)

    if max_possible_pct + 1e-9 < target:
        return "DEBAR RISK"
    elif current_pct + 1e-9 < target:
        return "AT RISK"
    elif current_pct + 1e-9 < target + 5.0:
        return "BORDERLINE"
    else:
        return "SAFE"


def simulate_what_if(attended, conducted, attend_more, skip_more, target=75.0):
    """Simulate attending attend_more classes and skipping skip_more classes."""
    old_pct = calculate_percentage(attended, conducted)
    new_attended = attended + attend_more
    new_conducted = conducted + attend_more + skip_more
    new_pct = calculate_percentage(new_attended, new_conducted)

    return {
        "old_pct": old_pct,
        "new_attended": new_attended,
        "new_conducted": new_conducted,
        "new_pct": new_pct,
        "change": new_pct - old_pct,
        "meets_target": (new_conducted > 0 and new_pct + 1e-9 >= target),
    }


def project_future_percentage(attended, conducted, remaining, attend_percent):
    """Project final attendance % when attending a chosen % of remaining classes."""
    expected_attend = round(remaining * (attend_percent / 100.0))
    if expected_attend < 0:
        expected_attend = 0
    if expected_attend > remaining:
        expected_attend = remaining

    final_attended = attended + expected_attend
    final_conducted = conducted + remaining
    new_pct = calculate_percentage(final_attended, final_conducted)
    return expected_attend, new_pct


def analyze_all_subjects(subjects, attendance, remaining_counts, target=75.0):
    """Build complete attendance analysis records for all subjects."""
    results = []

    for subject in subjects:
        code = subject["code"]
        record = attendance.get(code, {"conducted": 0, "attended": 0})
        conducted = record["conducted"]
        attended = record["attended"]
        missed = conducted - attended
        remaining = remaining_counts.get(code, 0)

        current_pct = calculate_percentage(attended, conducted)
        must_attend = classes_must_attend_semester(attended, conducted, remaining, target)
        can_leave = classes_can_leave_semester(attended, conducted, remaining, target)
        skip_now = safe_skips_now(attended, conducted, target)
        recover_now = consecutive_classes_to_recover(attended, conducted, target)
        max_possible = calculate_percentage(attended + remaining, conducted + remaining)
        min_possible = calculate_percentage(attended, conducted + remaining)
        status = get_status(attended, conducted, remaining, target)
        extra_needed = shortfall_if_attend_all(attended, conducted, remaining, target)

        results.append({
            "code": code,
            "name": subject["name"],
            "short_name": subject["short_name"],
            "conducted": conducted,
            "attended": attended,
            "missed": missed,
            "current_pct": current_pct,
            "remaining": remaining,
            "must_attend": must_attend,
            "can_leave": can_leave,
            "safe_skip_now": skip_now,
            "recover_now": recover_now,
            "max_possible_pct": max_possible,
            "min_possible_pct": min_possible,
            "status": status,
            "extra_needed": extra_needed,
        })

    return results


def calculate_overall(results, target=75.0):
    """
    Calculate weighted overall attendance using total attended / total conducted
    across all subjects (not a simple average of subject percentages).
    """
    total_attended = 0
    total_conducted = 0
    total_remaining = 0

    for item in results:
        total_attended += item["attended"]
        total_conducted += item["conducted"]
        total_remaining += item["remaining"]

    missed = total_conducted - total_attended
    current_pct = calculate_percentage(total_attended, total_conducted)
    must_attend = classes_must_attend_semester(total_attended, total_conducted, total_remaining, target)
    can_leave = classes_can_leave_semester(total_attended, total_conducted, total_remaining, target)
    max_possible = calculate_percentage(total_attended + total_remaining, total_conducted + total_remaining)
    status = get_status(total_attended, total_conducted, total_remaining, target)

    return {
        "code": "OVERALL",
        "short_name": "All Subjects Weighted",
        "attended": total_attended,
        "conducted": total_conducted,
        "missed": missed,
        "current_pct": current_pct,
        "remaining": total_remaining,
        "must_attend": must_attend,
        "can_leave": can_leave,
        "max_possible_pct": max_possible,
        "status": status,
    }


def priority_sort_key(item):
    """Return a sort key placing the most urgent subjects first."""
    priority_order = {
        "DEBAR RISK": 1,
        "AT RISK": 2,
        "BORDERLINE": 3,
        "SAFE": 4,
        "NO DATA": 5,
    }
    rank = priority_order.get(item["status"], 6)
    return (rank, item["current_pct"])


def rank_subjects_by_urgency(results):
    """Return a copy of results sorted from highest risk to safest."""
    ranked = list(results)
    ranked.sort(key=priority_sort_key)
    return ranked


def get_subject_advice(item, target=75.0):
    """Generate a clear, beginner-friendly advice sentence for one subject."""
    status = item["status"]
    rem = item["remaining"]
    max_pct = item["max_possible_pct"]

    if status == "NO DATA":
        return "No classes conducted or scheduled yet."

    if status == "DEBAR RISK":
        extra = item["extra_needed"]
        if extra > 0:
            return (
                f"Cannot reach {target:.0f}% in regular classes (max {max_pct:.1f}%). "
                f"Attend all {rem} left & apply for condonation / {extra} extra class(es)."
            )
        return (
            f"Cannot reach {target:.0f}% in regular classes (max {max_pct:.1f}%). "
            f"Attend all {rem} left & apply for condonation / extra classes."
        )

    if status == "AT RISK":
        return (
            f"Below {target:.0f}%. Must attend {item['must_attend']} of {rem} remaining "
            f"class(es) (can leave at most {item['can_leave']})."
        )

    if status == "BORDERLINE":
        return (
            f"Just above {target:.0f}%. Can leave {item['can_leave']} by semester end "
            f"(must attend {item['must_attend']} of {rem})."
        )

    return f"Comfortable! Can safely leave {item['can_leave']} of {rem} remaining class(es)."


def compare_scenarios(results, target=75.0):
    """
    Compare four attendance plans (100%, 85%, 75%, 50% of remaining classes)
    and return weighted overall projections plus which subjects stay safe or at risk.
    """
    plans = [
        (100, "Attend 100% of Remaining"),
        (85, "Attend 85% of Remaining"),
        (75, "Attend 75% of Remaining"),
        (50, "Attend 50% of Remaining"),
    ]

    comparisons = []

    for attend_pct, label in plans:
        total_final_att = 0
        total_final_cond = 0
        safe_count = 0
        at_risk_codes = []

        for item in results:
            exp_att, subj_final_pct = project_future_percentage(
                item["attended"], item["conducted"], item["remaining"], attend_pct
            )
            final_att = item["attended"] + exp_att
            final_cond = item["conducted"] + item["remaining"]
            total_final_att += final_att
            total_final_cond += final_cond

            if final_cond > 0 and subj_final_pct + 1e-9 >= target:
                safe_count += 1
            else:
                at_risk_codes.append(item["code"])

        overall_pct = calculate_percentage(total_final_att, total_final_cond)
        comparisons.append({
            "label": label,
            "attend_percent": attend_pct,
            "overall_attended": total_final_att,
            "overall_conducted": total_final_cond,
            "overall_pct": overall_pct,
            "safe_count": safe_count,
            "total_subjects": len(results),
            "at_risk_codes": at_risk_codes,
        })

    return comparisons
