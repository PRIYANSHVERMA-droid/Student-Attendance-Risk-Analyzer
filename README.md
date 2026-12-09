# Student Attendance Risk Analyzer

**Course:** Computational Thinking and Programming (`2026CSAE100`)  
**Institution:** Bennett University, Greater Noida — BTech CSE (Semester 1, Odd Semester AY 2026–27)  
**Batch / Section:** `B-9 / S-5`  
**Course Faculty:** Aanchal  
**Minimum Attendance Criteria:** `75.0%`  

---

## Team Members

| S.No. | Student Name | Enrollment No. |
| :---: | :--- | :--- |
| 1 | **Priyansh Verma** | `S26CSEU0320` |
| 2 | **Daksh Goel** | `S26CSEU0311` |
| 3 | **Parul Thakur** | `S26CSEU0312` |
| 4 | **Saksham Jain** | `S26CSEU0318` |
| 5 | **Nimit Raghav** | `S26CSEU0316` |

---

## Problem Statement & Overview

First-semester BTech CSE students must maintain at least **75.0% attendance** in every individual course to avoid debarment from end-semester examinations. Estimating attendance standing manually or averaging percentages across subjects is misleading because different courses carry unequal weekly lecture/tutorial/lab loads:

- **Naive Unweighted Mean Pitfall:** Averaging the 7 course percentages yields **82.2%**, hiding underlying debar risk.
- **Weighted Overall Attendance:** Summing actual attended vs. conducted sessions gives **156 / 201 = 77.6% (`BORDERLINE`)**, accurately reflecting semester-wide standing.

**Student Attendance Risk Analyzer** solves this with a calendar-aware Python CLI decision-support system tailored to Bennett University's official Odd Semester AY 2026–27 schedule (`14-08-2026` to `03-12-2026`: **69 teaching days**, **274 scheduled classes** across **7 courses**, **22 credits**, and **20 weekly slots**). Given an analysis date and target percentage, it computes exact remaining classes by excluding holidays and non-teaching calendar dates, flags debar risks early, budgets safe skips, calculates recovery requirements, and simulates semester-end outcomes.

---

## Features (12 CLI Menu Options)

Implemented in `main.py` as an interactive menu (`1`–`12`, `0` to exit):

1. **Attendance Dashboard** — Subject-wise & weighted overall summary, safe/borderline/at-risk/debar breakdown, and upcoming academic calendar alerts.
2. **Weekly Timetable & Subjects** — Displays the 20-slot Monday–Friday schedule alongside all 7 Semester-1 courses, credits, and faculty.
3. **Academic Calendar & Key Dates** — Shows official Bennett University holidays, mid-term/milestone dates, and remaining teaching days.
4. **Safe-Skip Calculator (`Can Leave`)** — Calculates how many upcoming scheduled classes a student can skip while still staying at or above the target percentage.
5. **Recovery Calculator (`Must Attend`)** — Computes both consecutive classes required immediately and minimum remaining classes needed to hit the target.
6. **What-If Simulator** — Lets students test custom future attendance combinations (`+Attend` / `+Skip` including extra/remedial classes) for a subject or overall.
7. **Future Attendance Predictor** — Projects final subject and semester percentages under user-chosen attendance assumptions.
8. **Subject Priority Ranking** — Ranks courses from highest urgency (`DEBAR RISK` / `AT RISK`) to lowest (`BORDERLINE` / `SAFE`).
9. **Scenario Comparison (`100%` / `85%` / `75%` / `50%`)** — Compares end-of-semester outcomes across four standardized attendance trajectories.
10. **Update My Attendance Records** — Interactive editor to update conducted/attended counts and persist them to `data/attendance.csv`.
11. **Change Target % or Analysis Date** — Dynamically shifts the target benchmark (default `75.0%`) or reference date to re-evaluate plans.
12. **Save Full Report to TXT File** — Exports dashboard, detailed table, priority ranking, and scenarios to `reports/attendance_report.txt`.

---

## Risk Categories & Core Logic

### Risk Classification (`Target T = 75.0%`)

| Status | Condition | Meaning |
| :--- | :--- | :--- |
| **SAFE** | Current `>= target + 5.0%` (default `>= 80.0%`) | Comfortable cushion above threshold. |
| **BORDERLINE** | `target <= Current < target + 5.0%` (`75.0%`–`79.9%`) | Currently eligible, but missing a few classes could drop below threshold. |
| **AT RISK** | `Current < target` AND `Max Possible >= target` | Below target, but still recoverable solely through remaining regular classes. |
| **DEBAR RISK** | `Current < target` AND `Max Possible < target` | Mathematically unrecoverable via regular remaining classes alone; requires remedial/extra classes or medical/duty condonation. |

### Core Formulas

Let $A$ = attended classes, $C$ = conducted classes, $R$ = remaining scheduled classes from analysis date to `03-12-2026`, and $t = \text{target} / 100$ (default $0.75$):

- **Current Percentage:**
  $$\text{Current \%} = \frac{A}{C} \times 100$$
- **Maximum Possible Percentage (attending all $R$ remaining classes):**
  $$\text{Max Possible \%} = \frac{A + R}{C + R} \times 100$$
- **Must-Attend Remaining Classes ($m \le R$):**
  $$m = \max\!\left(0,\; \left\lceil t(C + R) - A \right\rceil\right)$$
  *(If $m > R$, regular recovery is impossible and `Remedial / Condonation Shortfall` $= m - R$ or the extra classes $x$ satisfying $\frac{A + R + x}{C + R + x} \ge t$, i.e., $x = \left\lceil \frac{t(C + R) - (A + R)}{1 - t} \right\rceil$.)*
- **Safe-Skip Budget (`Can Leave`, out of remaining $R$):**
  $$\text{Can Leave} = \max\!\left(0,\; R - m\right)$$
- **Consecutive Recovery Streak ($k$ straight classes to reach $t$ right away):**
  $$k = \max\!\left(0,\; \left\lceil \frac{tC - A}{1 - t} \right\rceil\right)$$

---

## Project Structure

```text
Student-Attendance-Risk-Analyzer/
├── main.py                                          # Menu-driven CLI application (12 features + Exit)
├── calendar_helper.py                               # CSV loaders & calendar-aware teaching-day counter
├── calculations.py                                  # Percentages, risk labels, safe-skip, recovery & simulators
├── data/
│   ├── subjects.csv                                 # 7 Semester-1 courses, short names, credits & faculty
│   ├── timetable.csv                                # Weekly Monday–Friday timetable (20 slots/week)
│   ├── academic_calendar.csv                        # Odd Sem AY 2026–27 holidays & milestone dates
│   └── attendance.csv                               # Sample attendance dataset (156/201 across 7 subjects)
├── reports/
│   └── attendance_report.txt                        # Generated plain-text summary report
├── Student_Attendance_Risk_Analyzer_Report.docx     # Academic project report (38 pages)
├── Student_Attendance_Risk_Analyzer_Presentation.pptx # Project & viva presentation deck (14 slides)
├── README.md                                        # Project documentation & execution guide
└── .gitignore                                       # Excludes Python cache, IDE & temporary Office files
```

---

## Datasets (`data/`)

| Dataset File | Columns | Description |
| :--- | :--- | :--- |
| `data/subjects.csv` | `code, name, short_name, credits, faculty` | Defines all 7 BTech CSE Sem-1 courses totaling 22 credits. |
| `data/timetable.csv` | `day, time_slot, code, class_type, room, faculty` | Maps the 20 weekly Lecture/Tutorial/Lab slots across Monday–Friday. |
| `data/academic_calendar.csv` | `date, day, category, is_teaching_day, event` | Lists holidays, mid-terms, and non-teaching days between `2026-08-14` and `2026-12-03`. |
| `data/attendance.csv` | `code, conducted, attended` | Ships with a sample Semester-1 attendance dataset (`156/201` classes across 7 subjects); editable anytime via **Menu Option 10** or replaced during startup setup. |

---

## Requirements

- **Python 3.8+**
- **Zero External Dependencies:** Built strictly using the Python 3 Standard Library (`csv`, `datetime`, `os`). No `pip install` or virtual environment setup is required.

---

## Execution Steps

1. **Clone the repository:**
   ```bash
   git clone https://github.com/PRIYANSHVERMA-droid/Student-Attendance-Risk-Analyzer.git
   cd Student-Attendance-Risk-Analyzer
   ```

2. **Run the application:**
   ```bash
   python main.py
   ```
   > **Note:** On macOS/Linux use `python3 main.py` if `python` is mapped to Python 2 or missing; on Windows you may also use `py main.py`.

3. **Interact with the CLI:**
   - On startup, choose whether to load the saved sample dataset in `data/attendance.csv` or enter custom conducted/attended counts, then confirm the target percentage (`75.0%` default) and analysis date.
   - The **Attendance Dashboard** appears automatically, followed by the 12-option interactive menu (`1`–`12`, or `0` to exit).

---

## Sample Output (`26-11-2026` Snapshot)

```text
==================================================================================================
 BENNETT UNIVERSITY - STUDENT ATTENDANCE RISK ANALYZER
 BTech CSE | Semester 1 (Odd Sem AY 2026-27) | Course: 2026CSAE100
==================================================================================================
 Analysis Date : 26-11-2026 (Thursday)   |   Target Criteria : 75.0%
 Semester Span : 14-08-2026 to 03-12-2026
--------------------------------------------------------------------------------------------------
 Weighted Overall : 156 / 201  ->  77.6%  [BORDERLINE]
 Subject Summary  : Safe: 5/7   |   Debar Risk: 2 (2026CSAE100, 2026EECE110)
 Remaining Window : 5 Teaching Days Left  |  20 Classes Scheduled
--------------------------------------------------------------------------------------------------
   2026CSAE100  32 / 45  ->  71.1%  (Rem: 4, Max: 73.5%, Needs 3 remedial/extra)   [DEBAR RISK]
   2026EECE110  25 / 44  ->  56.8%  (Rem: 5, Max: 61.2%, Needs 27 remedial/extra)  [DEBAR RISK]
   2026CSAE101  30 / 35  ->  85.7%  [SAFE]
   2026MATH102  40 / 45  ->  88.9%  [SAFE]
   2026ENVS151   9 / 11  ->  81.8%  [SAFE]
   2026FSWD100  10 / 11  ->  90.9%  [SAFE]
   TREP101      10 / 10  -> 100.0%  [SAFE]
==================================================================================================
```

*End-Semester Scenario Forecast from `26-11-2026`:* Attending **100%** -> `79.6% (176/221)` | **85%** -> `77.8% (172/221)` | **75%** -> `77.8% (172/221)` | **50%** -> `74.2% (164/221, below 75%)`.

---

## Project Deliverables

- [Academic Project Report (DOCX — 38 Pages)](Student_Attendance_Risk_Analyzer_Report.docx) — Problem statement, feasibility, program flowchart, algorithms, verified CLI outputs, screenshots, team contributions, and full source code appendix.
- [Project Presentation Deck (PPTX — 14 Slides)](Student_Attendance_Risk_Analyzer_Presentation.pptx) — Architecture, datasets, formulas, live charts, verification summary, individual viva contributions, and speaker notes.
