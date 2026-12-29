"""Combine raw CSV files without rounding, leaving inapplicable fields empty."""
import csv
import sys
from pathlib import Path

rows = []
for file, count in [('original',450),('final',768),('original_budget',600),
                    ('final_budget',900),('critical',24)]:
    with Path(file+'.csv').open(newline='') as f:
        data=list(csv.DictReader(f))
        if len(data)!=count:
            raise ValueError(f'{file} has {len(data)} rows, expected {count}')
        rows.extend(data)
for row in rows:
    if row['method'].startswith('SciPy'):
        row['grid']=''
    if row['series']=='response' and row['method']=='revision':
        row['atol']='1e-12'
with open(sys.argv[1],'w',newline='',encoding='utf-8-sig') as f:
    fields='series case method grid curvature hit evaluations entry signal focal_net rival_net rankable policy atol responses tie kappa_t ref_entry ref_focal ref_rival focal_abs_error'.split()
    writer=csv.DictWriter(f,fields)
    writer.writeheader()
    writer.writerows(rows)
