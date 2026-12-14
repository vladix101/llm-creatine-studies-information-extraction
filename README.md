# LLM Information Extraction from Creatine Studies

Structured information extraction from **~300 scientific abstracts on creatine supplementation and muscle growth** using a Large Language Model, followed by data analysis of the extracted results.

> Project for the course **Advanced Data Analysis** (*Napredna analiza podataka*).

## Overview

Research on creatine is large and scattered: studies differ in population, dose, duration, co-supplements and in how they measure muscle size. This project turns free-text abstracts into a clean, analyzable table:

1. **Data collection** – candidate papers are gathered from scholarly APIs (Europe PMC, OpenAlex, Semantic Scholar, Crossref) and abstracts are scraped and cleaned.
2. **Filtering** – rule-based features plus manual review keep only human intervention studies that report muscle size / body composition outcomes (reviews, animal studies, protocols and duplicates are removed). Final input dataset: **302 abstracts (1991–2026)**. One hamster study that slipped through is dropped in the notebook, leaving **301**.
3. **LLM information extraction** – each abstract is passed to an OpenAI model (`gpt-5.4-mini`) through **LangChain structured output**, constrained by a **Pydantic schema**.
4. **Analysis** – the enriched dataset (301 studies, 274 of which measured muscle) is plotted to answer six questions, with a male-only view where it makes sense:
   1. Does a loading phase help?
   2. Is longer supplementation better?
   3. Does it matter how muscle was measured?
   4. Does study size matter?
   5. Did the conclusions change over the years?
   6. Do body mass and muscle gains go together?

## Extraction schema

Defined in [`Projekat.ipynb`](Projekat.ipynb) (`CreatineStudy`):

| Field | Description |
|---|---|
| `sample_size` | Total number of participants |
| `sex`, `age_group`, `training_status` | Participant characteristics |
| `creatine_dose`, `dose_unit`, `loading_phase` | Dosing protocol (g/day or g/kg/day) |
| `duration_weeks` | Supplementation length in weeks |
| `creatine_isolated` | Whether creatine is the only difference between the groups |
| `body_mass_increased` | Whether body mass increased with creatine |
| `muscle_measure` | How muscle was measured (lean mass, fat-free mass, thickness, cross-sectional area...) |
| `muscle_result` | Effect on muscle size / lean mass vs. control |

Enums restrict the model to a fixed set of values, and optional fields may be left empty. The muscle result can be inferred from context when the direction is clear, and a clear advantage counts as `better` even without statistical significance, so the shares of positive results should be read with that in mind.

## Repository structure

```
├── Projekat.ipynb                     # Main notebook: LLM extraction pipeline + analysis
├── requirements.txt                   # Python dependencies
├── data/
│   ├── creatine_abstracts.csv         # Final dataset of 302 abstracts
│   └── enriched_results.csv           # LLM-extracted structured data (301 studies)
├── Helper data/                       # Intermediate datasets (candidates, groups, removed papers, fixes, early sample)
└── Skrejperi i helper f-je/           # Scrapers and helper scripts
    ├── scraper_abstrakti.py           # Downloads abstracts (Europe PMC → OpenAlex → Semantic Scholar → Crossref)
    ├── scraper_playwright.py          # Finds additional papers via the Europe PMC REST API
    ├── popravi_tekst.py               # Re-downloads and fixes badly cleaned abstracts
    ├── napravi_csv.py                 # Merges sources and removes duplicates
    ├── feat.py                        # Regex-based text features used for filtering
    ├── izaberi_500.py                 # Rule-based pre-selection of candidate studies
    └── finalna_A.py                   # Builds the final dataset after manual review
```

## Getting started

```bash
git clone https://github.com/vladix101/llm-creatine-studies-information-extraction.git
cd llm-creatine-studies-information-extraction
pip install -r requirements.txt
cp .env.example .env    # then add your OpenAI API key
jupyter notebook Projekat.ipynb
```

Running the extraction cell calls the OpenAI API once per abstract, which costs money. To only redraw the plots, skip it and load the saved results instead:

```python
enriched = pd.read_csv('./data/enriched_results.csv')
```

## Tech stack

Python · pandas · Pydantic · LangChain · OpenAI API · Matplotlib · Requests · Playwright · Jupyter
