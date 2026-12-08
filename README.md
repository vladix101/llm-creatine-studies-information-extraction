# LLM Information Extraction from Creatine Studies

Structured information extraction from **~300 scientific abstracts on creatine supplementation and muscle growth** using a Large Language Model, followed by data analysis of the extracted results.

> Project for the course **Advanced Data Analysis** (*Napredna analiza podataka*).

## Overview

Research on creatine is large and scattered: studies differ in population, dose, duration, co-supplements and in how they measure muscle size. This project turns free-text abstracts into a clean, analyzable table:

1. **Data collection** – candidate papers are gathered from scholarly APIs (Europe PMC, OpenAlex, Semantic Scholar, Crossref) and abstracts are scraped and cleaned.
2. **Filtering** – rule-based features plus manual review keep only human intervention studies that report muscle size / body composition outcomes (reviews, animal studies, protocols and duplicates are removed). Final dataset: **302 studies (1991–2026)**.
3. **LLM information extraction** – each abstract is passed to an OpenAI model (`gpt-5-mini`) through **LangChain structured output**, constrained by a **Pydantic schema**.
4. **Analysis** – the enriched dataset is analysed to see how creatine affects muscle mass and body fat across populations, doses and study designs.

## Extraction schema

Defined in [`schema.py`](schema.py) (`CreatineStudy`):

| Field | Description |
|---|---|
| `sample_size` | Total number of participants |
| `sex`, `age_group`, `training_status` | Participant characteristics |
| `creatine_dose`, `dose_unit`, `loading_phase` | Dosing protocol (g/day or g/kg/day) |
| `duration_weeks` | Supplementation length in weeks |
| `co_supplement`, `creatine_isolated` | Other supplements and whether creatine is the only difference between groups |
| `muscle_result`, `muscle_evidence` | Effect on muscle size / lean mass vs. control + supporting sentence |
| `fat_result`, `body_mass_increased` | Effect on body fat and body mass |
| `outcomes` | List of individual muscle outcomes (`measure`, `unit`, `creatine_change`, `control_change`, `result`) |

Enums restrict the model to a fixed set of values, and optional fields default to empty so the model does not invent missing numbers.

## Repository structure

```
├── Projekat.ipynb                     # Main notebook: LLM extraction pipeline + analysis
├── schema.py                          # Pydantic extraction schema
├── data/
│   ├── creatine_abstracts.csv         # Final dataset of 302 abstracts
│   └── enriched_sample_of_creatine_studies.csv   # LLM-extracted structured data
├── Helper data/                       # Intermediate datasets (all candidates, groups, removed papers, fixes)
└── Skrejperi i helper f-je/           # Scrapers and helper scripts
    ├── scraper_abstrakti.py           # Downloads abstracts (Europe PMC → OpenAlex → Semantic Scholar → Crossref)
    ├── scraper_playwright.py          # Finds additional papers via the Europe PMC REST API
    ├── popravi_tekst.py               # Re-downloads and fixes badly cleaned abstracts
    ├── napravi_csv.py                 # Merges sources and removes duplicates
    ├── feat.py                        # Regex-based text features used for filtering
    ├── izaberi_500.py                 # Rule-based pre-selection of candidate studies
    ├── finalna_A.py                   # Builds the final dataset after manual review
    └── kreatin_schema*.py             # Earlier versions of the extraction schema
```

## Getting started

```bash
git clone https://github.com/vladix101/llm-creatine-studies-information-extraction.git
cd llm-creatine-studies-information-extraction
pip install -r requirements.txt
cp .env.example .env    # then add your OpenAI API key
jupyter notebook Projekat.ipynb
```

## Tech stack

Python · pandas · Pydantic · LangChain · OpenAI API · Requests · Playwright · Jupyter
