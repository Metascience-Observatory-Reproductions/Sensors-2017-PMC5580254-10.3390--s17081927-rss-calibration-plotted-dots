"""Prints the HTML table of the README (published vs generated), built from compare.csv."""
import csv

rows = list(csv.DictReader(open("compare.csv", encoding="utf-8")))
sel = rows[:5] + rows[-5:]
print('<table>\n<tr><th rowspan="2">sample</th><th rowspan="2">rand draw</th><th colspan="2">Distance (m)</th><th colspan="2">RSS (dBm)</th></tr>')
print("<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>")
for i, r in enumerate(sel):
    if i == 5:
        print('<tr><td colspan="6">... 984 more rows in compare.csv</td></tr>'.replace("... ", "&hellip; "))
    print(f"<tr><td>{r['sample']}</td><td>{r['rand_position']}</td><td>{float(r['Distance (m)_published']):.3f}</td>"
          f"<td>{float(r['Distance (m)_generated']):.3f}</td><td>{float(r['RSS (dBm)_published']):.2f}</td>"
          f"<td>{float(r['RSS (dBm)_generated']):.2f}</td></tr>")
print("</table>")
