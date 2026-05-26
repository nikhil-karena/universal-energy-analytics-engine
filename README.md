# Universal Energy Analytics Engine

**An enterprise-grade, orchestrated Python ETL pipeline and Multi-Mode Commercial Dashboard.**

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![SQLite](https://img.shields.io/badge/SQLite-Data_Warehouse-lightgrey.svg)
![Tableau](https://img.shields.io/badge/Tableau-BI_Dashboard-orange.svg)

[🔗 **View the Live Interactive Dashboard on Tableau Public**](https://public.tableau.com/app/profile/nikhil.karena/viz/GermanGridAnalyticsDynamicYieldExposureDashboard/Dashboard1)

![Dashboard Preview](assets/dashboard_preview.png)

## 📌 Strategic Overview
This repository houses an automated ETL pipeline that processes raw generation volumes and pricing data from the European grid. 

Utilizing a decoupled JSON configuration and a master Python orchestrator, a single codebase dynamically generates distinct business intelligence logic for:
1. **Portfolio Trading:** Spot market PnL and negative price cannibalization.
2. **Digital Grid Operations:** Physical asset availability and opportunity-cost anomaly detection.
3. **Project Finance:** Long-term techno-economic yield simulation with system loss derating.

## 🏗️ System Architecture
- **Extraction (`src/fetcher.py`):** Fault-tolerant ingestion script interfacing with the SMARD API to dynamically download the German asset generation stack.
- **The Orchestrator (`orchestrator.py`):** Automates the sequential execution of ETL pipelines, dynamically rewriting JSON configuration states to generate a unified, multi-departmental BI master file.
- **The Engine (`src/pipeline.py`):** Enterprise batch-processing script that stacks distinct asset classes, aligns temporal price vectors, applies business logic, and loads data into a normalized SQLite warehouse.
- **BI Layer:** A Single-Page Application (SPA) built in Tableau, utilizing Calculated Fields to extract the "True Capture Price" of volatile renewable assets compared to generic market averages.