# AI Usage & Impact Dashboard

Interactive Streamlit dashboard for the supplied students-and-professionals AI
usage survey.

## Run it

From this folder, install the requirements and start the app:

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The dashboard opens in your browser. It loads the included CSV by default; use
the sidebar uploader to explore another CSV with the same columns.

Filters include user type, country, AI tool, and age. The dashboard shows
respondent counts, average daily AI use and productivity, recommendation rate,
tool and purpose breakdowns, time saved, and the relationship between AI usage
and productivity.

Blank numeric values are excluded from averages. Hours containing text such as
`1 hrs` are parsed as numbers. The source does not specify currency units for
income or AI cost.
