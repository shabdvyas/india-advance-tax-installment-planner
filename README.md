# India Advance Tax Installment Planner

![Python](https://img.shields.io/badge/Python-3.x-blue)

Plans the four advance-tax instalments (15 Jun / 15 Sep / 15 Dec / 15 Mar) with cumulative targets, shortfall interest estimates and a payment calendar.

## Features

- Cumulative 15% / 45% / 75% / 100% instalment targets
- Shortfall tracking against tax already paid / TDS
- Simple 1%-per-month interest estimate on shortfalls (234C-style)
- Month-wise savings plan to stay ahead of each due date

## How to run

```bash
python3 india_advance_tax_installment_planner.py
```

Runs a non-interactive demo with example scenarios. Python 3.10+, standard library only — no installation needed. Import `analyze(...)` / `demo_reports()` from the module to use it in your own code.

> Note: educational estimate only, not tax advice. Verify current rules before paying.


## Author

**Shabd Vyas — AI Engineer**

- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
