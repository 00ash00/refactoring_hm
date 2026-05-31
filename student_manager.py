"""Business logic for the student grade management system."""

from collections import Counter
from datetime import datetime

from utils import (
    format_name_for_report,
    validate_email,
    log_action,
    get_letter_grade,
)


# Module-level constants (all magic numbers gathered here)

TOTAL_CLASSES = 40            # number of classes in a semester
GPA_DIVISOR = 25              # converts numeric avg (0-100) to 4.0 scale
SCHOLARSHIP_MIN_AVG = 85      # numeric avg threshold for scholarship
SCHOLARSHIP_MIN_ATT = 35      # min classes attended for scholarship
TIMESTAMP_FMT = "%Y-%m-%d %H:%M:%S"


class StudentManager:

    """
    Stores students and orchestrates grade/attendance processing.

    """

    def __init__(self):

        self.students = []
        self.processed_count = 0
        self.notification_log = []

    def add_student(self, student):

        self.students.append(student)

    # helpers

    def _now(self):

        return datetime.now().strftime(TIMESTAMP_FMT)

    def _log_notification(self, student, message, kind):

        self.notification_log.append({

            "to": student.email,
            "message": message,
            "sent_at": self._now(),
            "type": kind,
        })

        log_action("NOTIFICATION", f"{kind.capitalize()} "
                                   f"{'warning' if kind == 'attendance' else 'notification'} "
                                   f"sent to {student.email}")

    # processing

    def process_grades(self, send_notifications=True, notification_prefix="Dear"):

        """
        Compute final grade + GPA for each student; send notifications.

        """

        for s in self.students:

            avg = sum(s.grades) / len(s.grades) if s.grades else 0
            s.final_grade = get_letter_grade(avg)
            s.gpa = avg / GPA_DIVISOR

            if avg >= SCHOLARSHIP_MIN_AVG and s.attendance_count >= SCHOLARSHIP_MIN_ATT:
                s.scholarship_eligible = True
            self.processed_count += 1

            if send_notifications and validate_email(s.email):
                msg = (f"{notification_prefix} {s.name}, your grade is "
                       f"{s.final_grade} (GPA: {round(s.gpa, 2)})")
                self._log_notification(s, msg, "grade")

        return self.students


    def process_attendance(self, send_notifications=True,
                           notification_prefix="Important:",
                           min_attendance_pct=75, include_warnings=True):

        """
        Flag students under min_attendance_pct; send warning notifications.

        """

        for s in self.students:
            rate = s.attendance_count / TOTAL_CLASSES * 100

            if rate < min_attendance_pct:
                s.warning = True

                if include_warnings:
                    s.notes.append(f"Low attendance warning: {round(rate, 1)}%")

                if send_notifications and validate_email(s.email):
                    msg = (f"{notification_prefix} {s.name}, "
                           f"attendance warning: {round(rate, 1)}%")
                    self._log_notification(s, msg, "attendance")
            self.processed_count += 1

        return self.students


    def update_statuses(self):

        """
        Set each student's status based on grade and attendance flags.

        """

        for s in self.students:

            if s.final_grade == "F":
                s.status = "probation"

            elif s.warning:
                s.status = "warning"

            else:
                s.status = "good_standing"
            self.processed_count += 1

        return self.students

    # reports

    def _sort_students(self, students, sort_by):

        if sort_by == "name":
            return sorted(students, key=lambda x: x.name)

        if sort_by == "grade":
            return sorted(students, key=lambda x: x.gpa or 0, reverse=True)

        if sort_by == "attendance":
            return sorted(students, key=lambda x: x.attendance_count, reverse=True)

        if sort_by == "id":
            return sorted(students, key=lambda x: x.student_id)

        return students


    def _report_header(self, title):

        return [
            "=" * 60,
            title,
            f"Generated: {self._now()}",
            "=" * 60,
            "",
        ]


    def _grade_report(self, students, include_header, include_summary, sort_by):

        lines = self._report_header("STUDENT GRADES REPORT") if include_header else []

        for s in self._sort_students(students, sort_by):
            line = (f"  {format_name_for_report(s.name):<30} "
                    f"| Grade: {s.final_grade or 'N/A':<3} "
                    f"| GPA: {s.gpa or 0:.2f}")

            if s.scholarship_eligible:
                line += " | ★ SCHOLARSHIP"

            lines.append(line)

        if include_summary:

            gpas = [s.gpa for s in students if s.gpa is not None]
            avg_gpa = sum(gpas) / len(gpas) if gpas else 0
            grade_counts = Counter(s.final_grade for s in students)
            scholarship_count = sum(1 for s in students if s.scholarship_eligible)
            lines += [
                "",
                "-" * 60,
                f"  Total Students: {len(students)}",
                f"  Average GPA: {avg_gpa:.2f}",
                f"  Grade Distribution: "
                f"A={grade_counts['A']}, B={grade_counts['B']}, "
                f"C={grade_counts['C']}, D={grade_counts['D']}, F={grade_counts['F']}",
                f"  Scholarship Eligible: {scholarship_count}",
            ]

        return lines


    def _attendance_report(self, students, include_header, include_summary, sort_by):

        lines = self._report_header("STUDENT ATTENDANCE REPORT") if include_header else []

        for s in self._sort_students(students, sort_by):

            rate = s.attendance_count / TOTAL_CLASSES * 100
            mark = "⚠️" if s.warning else "✓"
            lines.append(f"  {format_name_for_report(s.name):<30} "
                         f"| Attended: {s.attendance_count}/{TOTAL_CLASSES} "
                         f"({rate:.0f}%) {mark}")

        if include_summary:

            total_att = sum(s.attendance_count for s in students)
            avg_att = total_att / len(students) if students else 0
            warning_count = sum(1 for s in students if s.warning)
            lines += [
                "",
                "-" * 60,
                f"  Total Students: {len(students)}",
                f"  Average Attendance: {avg_att:.1f}/{TOTAL_CLASSES} "
                f"({avg_att / TOTAL_CLASSES * 100:.0f}%)",
                f"  Students with Warnings: {warning_count}",
            ]

        return lines


    def generate_report(self, students, report_type="grades",
                        include_header=True, include_summary=True, sort_by="name"):

        """Build a textual report. Dispatches to a private builder per type."""

        if report_type == "grades":
            lines = self._grade_report(students, include_header, include_summary, sort_by)

        elif report_type == "attendance":
            lines = self._attendance_report(students, include_header, include_summary, sort_by)

        else:
            lines = []

        return "\n".join(lines)

    # statistics

    def get_statistics(self, students):

        """
        Return a dict of summary stats over the given students.

        """

        if not students:

            return {}

        gpas = [s.gpa for s in students if s.gpa is not None]
        grade_counts = Counter(s.final_grade for s in students)
        warnings = sum(1 for s in students if s.warning)
        scholarship = sum(1 for s in students if s.scholarship_eligible)
        passed = sum(grade_counts[g] for g in ("A", "B", "C", "D"))

        return {
            "total": len(students),
            "avg_gpa": round(sum(gpas) / len(gpas), 2) if gpas else 0,
            "highest_gpa": round(max(gpas), 2) if gpas else 0,
            "lowest_gpa": round(min(gpas), 2) if gpas else 0,
            "grade_a": grade_counts["A"],
            "grade_b": grade_counts["B"],
            "grade_c": grade_counts["C"],
            "grade_d": grade_counts["D"],
            "grade_f": grade_counts["F"],
            "warnings": warnings,
            "scholarship_eligible": scholarship,
            "pass_rate": round(passed / len(students) * 100, 1),
        }