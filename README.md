# Personal Expense and Spending Pattern Analysis

Analyze INR transactions locally with pandas and NumPy. Matplotlib and Seaborn generate six charts and a four-panel dashboard.

## Start in VS Code

Extract the ZIP, open the folder containing this README, then open a terminal. Python 3.11 is recommended. On Windows PowerShell run

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe personal_expense_analyzer.py
```

On macOS or Linux run

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python personal_expense_analyzer.py
```

For the commands below, use the virtual environment's Python. On Windows replace `python` with `.\.venv\Scripts\python.exe` if the environment is inactive.

## Explore the results

Select a category on the left to refresh monthly spending, weekday totals, payment totals and the log-scale distribution. Choose **All** to reset. Close the window to exit. A graphical desktop and a Matplotlib GUI backend such as TkAgg are needed for interaction.

- `python personal_expense_analyzer.py --headless` writes seven PNGs in `output/` without opening a window. The saved dashboard shows all categories.
- `python personal_expense_analyzer.py --tables-only` prints summaries using only pandas and NumPy.
- `python -m unittest -v` checks the bundled sample.

Initial verification covered calculations and tests only; the charts and graphical dashboard were not tested because Matplotlib was unavailable in the testing environment.

The console shows category totals and shares, the latest five months of spending and savings, weekday averages, payment shares, budget differences, the six largest flagged expenses and seasonal averages. Weekday averages count every calendar day in the covered interval. The trend uses a trailing three-month mean. Budget comparisons average across months present in the file. Positive differences mean overspending. Within each category, sample z-scores rounded to one decimal above 3 flag unusually large purchases. The heatmap uses thousands of rupees.

## Sample and custom data

The included CSV is synthetic. It covers November 2023 through October 2026. Cleaning removes 20 duplicates and 20 invalid rows from 2,946 rows. The 2,906 remaining expenses total INR 1,432,056. Spending exceeds INR 45,000 in five months. The generator models larger weekend purchases, seasonal bills, travel and occasional large expenses. Individual amounts, dates and subgroup statistics are simulated.

Run `python generate_data.py` to overwrite **expense_data.csv** with the deterministic sample. Keep personal data in a separate file and run `python personal_expense_analyzer.py --csv private.csv`. Use the following header and ISO dates.

```csv
date,category,description,amount,payment_mode
2026-10-01,Groceries,Vegetables,250,UPI
```

Use positive rupee amounts. Match the categories in `BUDGET` for comparisons. Change that dictionary and `MONTHLY_INCOME` in personal_expense_analyzer.py to adjust limits. Additional CSVs and output images are ignored by Git. Only the synthetic expense_data.csv should be committed.

