# Netflix Content Intelligence Dashboard

## Project Overview
Netflix Content Intelligence is a data analytics project that explores Netflix's movies and TV shows catalogue. It uses data cleaning, exploratory data analysis, SQL queries, and an interactive Streamlit dashboard to identify content trends and patterns.

## Features
- Data cleaning and preprocessing using Pandas.
- Exploratory Data Analysis (EDA).
- Feature engineering to derive additional insights.
- SQLite database creation and SQL-based analysis.
- Movie and TV Show distribution analysis.
- Top genres and country-wise content analysis.
- Netflix content addition trends over time.
- Movie duration analysis.
- Interactive dashboard with filters.
- Download filtered data as a CSV file.

## Technologies Used
- Python
- Pandas
- Plotly
- Streamlit
- SQLite
- Jupyter Notebook

## Project Structure
```text
Netflix-Data-Analysis/
├── dashboard/
│   └── dash.py
├── data/
│   ├── raw/
│   └── processed/
├── notebooks/
├── scripts/
├── visualizations/
├── README.md
├── requirements.txt
└── .gitignore
```

## How to Run the Project

### 1. Clone the repository
```bash
git clone <your-github-repository-url>
cd Netflix-Data-Analysis
```

### 2. Create a virtual environment
```bash
python3 -m venv .venv
```

### 3. Activate the environment

For macOS:
```bash
source .venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the dashboard
```bash
streamlit run dashboard/dash.py
```

## Key Analysis Areas
- Distribution of Movies and TV Shows.
- Most common content genres.
- Countries contributing the most titles.
- Year-wise content addition trends.
- Distribution of movie durations.
- Comparison between Movies and TV Shows.

## Dataset
The project uses the Netflix titles dataset containing information about movies and TV shows, including title, director, cast, country, release year, rating, duration, and genres.

Add the original dataset source and attribution here before publishing the repository.

## Author
Developed as a data analytics project using Python, SQL, and Streamlit.
