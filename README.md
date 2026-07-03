# Data-Driven Analysis of Global Cinema Trends

![Web Scraping](https://img.shields.io/badge/Web%20Scraping-Selenium%20%26%20BeautifulSoup-orange)
![ETL Pipeline](https://img.shields.io/badge/ETL-333K%2B%20Records-blue)
![Analytics](https://img.shields.io/badge/Analytics-182K%2B%20Films-purple)
![Dashboard](https://img.shields.io/badge/Dashboard-8%20Visualizations-green)


### An End-to-End Analytics Pipeline for Audience Engagement, Genre Performance, and Industry Trends

> Data Engineering • Analytics • Visualization • Business Intelligence

---

# Overview

This project presents an end-to-end analytics workflow designed to uncover patterns behind audience engagement, genre performance, and long-term industry trends in global cinema.

Using over **182,000 feature films** and **350,000+ genre-film relationships**, the project combines:

* Data acquisition and processing pipelines
* Feature engineering workflows
* Interactive analytical dashboards
* Visual analytics
* Professional reporting
* Insight generation

The objective is to answer a simple question:

> **What characteristics consistently appear in successful films, and what can the industry learn from large-scale audience behaviour?**

---

# Project Highlights

* Processed **333K+ raw records** into a curated dataset of **182K+ feature films**
* Engineered a complete **data acquisition, parsing, cleaning, and feature engineering pipeline**
* Built an interactive **Plotly Dash dashboard** featuring **8 analytical visualizations**
* Evaluated **350K+ genre-film relationships** spanning multiple decades
* Produced a professional **12-page analytical report**
* Demonstrated dynamic web scraping workflows using **Selenium** and **BeautifulSoup**
* Generated actionable insights on audience behaviour, genre dynamics, and industry evolution

---

# Dashboard Preview

## Audience Quality Analysis

![Average Rating by Genre](results/Average_Rating_by_Genre.png)

---

## Industry Evolution Analysis

![Genre Share Trends](results/Decade_Genre_Heatmap.png)

---

## Quality vs Audience Reach

![Genre Sweet Spot Matrix](results/Genre_Sweet_Spot_Matrix.png)

---

# Analytical Objectives

This project investigates:

1. What does an average film look like from an audience perspective?
2. Does audience reach correlate with perceived quality?
3. Which genres consistently achieve stronger ratings?
4. Which genres are high-risk versus reliable?
5. How have audience preferences evolved across decades?
6. Is there an optimal runtime associated with stronger audience reception?
7. Which genres balance both quality and audience engagement?
8. What factors most strongly characterize successful films?

---

# Workflow

```text
Official Public Dataset
            │
            ▼
     Data Acquisition
            │
            ▼
   Streaming Parsing & Joining
            │
            ▼
 Data Cleaning & Feature Engineering
            │
            ▼
 Interactive Analytics Dashboard
            │
            ▼
      Analytical Report
            │
            ▼
    Strategic Insights
```

---

# Key Findings

### Audience Ratings Show Strong Consensus

* Median audience rating is **6.20**
* Most films fall within the **5.5–7.5** range
* Ratings above **7.5** represent top-tier audience reception

### Quality and Reach Reinforce Each Other

* High-reach films overwhelmingly maintain strong ratings
* Poorly rated films rarely achieve large-scale engagement
* Audience reach and quality show a clear positive relationship

### Genre Matters

* **Documentary** achieves the highest average rating (**7.12**)
* **Biography** offers the strongest balance of quality and reach
* **Horror** exhibits the highest variance and lowest average rating

### Industry Trends Continue to Shift

* **Thriller** and **Documentary** are the fastest-growing genres
* **Comedy** and **Romance** continue to decline in production share
* Annual production volume increased nearly **5×** while average ratings remained stable

### Runtime Has a Clear Sweet Spot

* Highest-performing films cluster between **90–120 minutes**
* Extremely short and long films perform worse on average
* The **100–120 minute** range consistently attracts stronger audience reception

---

# Deliverables

This repository includes:

* Data Acquisition Pipeline
* Data Processing Pipeline
* Interactive Analytics Dashboard
* Visual Analytics Suite
* Professional Analytical Report
* Reproducible Data Workflow
* Web Scraping Demonstration

---

# Web Scraping Demonstration

The repository includes a Selenium-based scraping workflow demonstrating:

* Browser automation
* Dynamic page interaction
* JavaScript-rendered pagination
* HTML parsing using BeautifulSoup
* Structured data extraction

This scraper is included solely for demonstration purposes.

All project analyses use official publicly available datasets to ensure reproducibility, legality, and long-term maintainability.

---

# Project Structure

```text
cinema_analytics/
│
├── imdbscrap_selenium.py
│
├── src/
│   ├── data_acquire.py
│   ├── data_parse.py
│   ├── data_clean.py
│   └── utils_io.py
│
├── app/
│   └── dash_app.py
│
├── data/
│   └── processed/
│       ├── imdb_movies_core.parquet
│       ├── imdb_movies_clean.parquet
│       └── imdb_movies_genre_long.parquet
│
├── results/
│   ├── Ratings_Distribution.png
│   ├── Film_Output_Mean_Rating_Trend.png
│   ├── Average_Rating_by_Genre.png
│   ├── Rating_vs_Audience_Reach_scatter.png
│   ├── Genre_Risk_Profile.png
│   ├── Genre_Sweet_Spot_Matrix.png
│   ├── Decade_Genre_Heatmap.png
│   └── Runtime_vs_Rating_Density.png
│
├── report/
│   └── final_report.pdf
│
├── schema/
├── requirements.txt
└── README.md
```

---

# Setup & Execution

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Data Preparation

```bash
python src/data_acquire.py
python src/data_parse.py
python src/data_clean.py
```

### Launch Dashboard

```bash
python app/dash_app.py
```

Open:

```text
http://localhost:8050
```

---

# Analytical Report

A detailed professional report is included:

```text
report/final_report.pdf
```

The report contains:

* Methodology
* Data limitations
* Eight analytical studies
* Visual findings
* Strategic interpretations
* Final recommendations

---

# Tech Stack

| Category        | Tools                   |
| --------------- | ----------------------- |
| Programming     | Python                  |
| Data Processing | Pandas, NumPy, PyArrow  |
| Dashboarding    | Plotly Dash             |
| Visualization   | Plotly, Matplotlib      |
| Web Scraping    | Selenium, BeautifulSoup |
| Reporting       | LaTeX (Overleaf)        |
| Storage         | Parquet                 |

---

# Data Source

IMDb Non-Commercial Datasets

https://datasets.imdbws.com

Licensed under IMDb's Non-Commercial Licensing Agreement.

This project is intended solely for educational and analytical purposes.

---

# Author

**Krish Dange**

B.Tech Artificial Intelligence & Data Analytics
Indian Institute of Technology Madras
