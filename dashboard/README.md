# Airline Intelligence — BDA Analytics Dashboard

Modular Streamlit analytics platform for **P6: Airline Delay Analysis**.

## Features
- **9 Interactive Pages:** Executive Overview, Data & HDFS Explorer, MapReduce Analytics, Apache Pig Analytics, Apache Hive Analytics, Visual Analytics, Performance & Benchmarking, System Architecture, and Documentation & Report.
- **Faculty Presentation Mode:** Clean 9-slide guided demo mode with presenter notes and Next/Previous navigation.
- **Zero Data Duplication:** Reads saved outputs directly from `../results/`, `../evidence/`, `../data/processed/`, and `../report/`.

## Installation & Launch
From the `BDA_Project` root directory:
```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```
Open `http://localhost:8501` in your browser.
