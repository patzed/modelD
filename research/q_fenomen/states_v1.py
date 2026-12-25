"""Rekonstruerar SEL-CLAUDE-1 v1.1:s aktivering för D och F dag för dag (samma listor och samma regel som
d_event_v1.py, f_event_v1.py och sel_claude_v1_1.py; ingen parameter ändrad), samt A_fysisks väckningsdatum
ur a_intensitet_v1_sammanfattning.json (sha256 cb5fb0e4...). TECH och INST: UNKNOWN.
python3 -I states_v1.py <ut.csv>"""
import sys, csv, datetime as dt
d = dt.date.fromisoformat
D_ON = ["1950-06-26","1962-10-23","1973-10-08","1973-10-17","1979-11-05","1990-08-02","2001-09-17","2003-03-20","2014-03-03","2022-02-24","2023-10-09"]
D_OFF = ["1953-07-27","1962-10-29","1973-10-22","1991-01-17"]
F_ON = ["1930-06-17","1971-08-16","2018-03-01","2018-03-22","2018-06-15","2018-09-17","2019-05-06","2019-08-01","2019-08-23","2025-04-03"]
F_OFF = ["2018-12-03","2019-10-11","2019-12-13","2025-04-09","2025-05-12"]
A_WAKE = ["2003-03-27","2020-02-21"]  # forsta HIGH utanfor ursprung (SARS, COVID)
COV = {"D": d("1950-01-01"), "F": d("1930-01-01")}
def ev_score(on, off, t):
    last = max((d(x) for x in on if d(x) <= t), default=None)
    if last is None: return 0.0
    if any(last < d(x) <= t for x in off): return 0.0
    s = 2 ** (-(t - last).days / 28); return s if s >= 0.05 else 0.0
if __name__ == "__main__":
    t, end = d("1870-01-01"), d("2026-12-22")
    with open(sys.argv[1], "w", newline="") as f:
        w = csv.writer(f); w.writerow(["datum", "D", "F"])
        while t <= end:
            row = [t.isoformat()]
            for k, on, off in (("D", D_ON, D_OFF), ("F", F_ON, F_OFF)):
                row.append("UNKNOWN" if t < COV[k] else round(100 * ev_score(on, off, t), 1))
            w.writerow(row); t += dt.timedelta(1)
