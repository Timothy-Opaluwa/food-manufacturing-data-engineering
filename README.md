# Food Manufacturing Data Engineering

An end-to-end cloud data engineering project that transforms real-world food manufacturing and experimental datasets into validated, analysis-ready data models and interactive business intelligence dashboards.

## Project Overview

The project covers five analytical areas:

- Beverage manufacturing and operational performance
- Yeast cultivation and fermentation monitoring
- Food safety and microbial treatment effectiveness
- Product quality and storage stability
- Data quality and reliability

The source datasets are independent and do not represent a single integrated manufacturing facility.

All datasets are real-world publicly available datasets licensed under CC BY 4.0.

## Project Highlights

| Metric | Result |
|---|---:|
| Source files, including extracted files | 130 |
| Local source data footprint | 631.50 MB |
| Transformed source records | 450,983 |
| BigQuery silver tables | 10 |
| dbt models | 32 |
| Passed dbt tests | 33 |
| Analytical data marts | 7 |
| Airflow pipeline tasks | 10 |
| Power BI dashboard pages | 5 |
| Business questions answered | 15 |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data ingestion, transformation and validation |
| Pandas | Data cleaning and processing |
| PyArrow | Parquet file generation |
| Google Cloud Storage | Cloud data storage |
| Google BigQuery | Cloud data warehouse |
| SQL | Data transformation and analysis |
| dbt | Data modeling, testing and documentation |
| Apache Airflow | Pipeline orchestration |
| Docker | Containerized execution environment |
| PostgreSQL | Airflow metadata database |
| Power BI | Interactive reporting and visualization |
| Git and GitHub | Version control |
| GitHub Actions | Continuous integration |

## Data Architecture

```mermaid
flowchart TD
    A["Real-world datasets - Zenodo"] --> B["Python ingestion and checksum verification"]
    B --> C["Raw data - Bronze"]
    C --> D["Python cleaning and transformation"]
    D --> E["Validated Parquet files"]
    C --> F["Google Cloud Storage"]
    E --> F
    F --> G["BigQuery - Silver"]
    G --> H["dbt staging models"]
    H --> I["Intermediate models"]
    H --> J["Fact and dimension models"]
    I --> K["Analytical marts - Gold"]
    J --> K
    K --> L["Power BI dashboards"]
    K --> M["Business insights"]
    N["Apache Airflow and Docker"] -.-> B
    N -.-> D
    N -.-> G
    N -.-> H
```

## Data Sources

| Dataset | Analytical Purpose |
|---|---|
| [Beverage bottling](https://doi.org/10.5281/zenodo.18146866) | Production volume, operating efficiency and downtime |
| [Yeast cultivation](https://doi.org/10.5281/zenodo.19690248) | Fermentation performance and process monitoring |
| [Microbial kinetics](https://doi.org/10.5281/zenodo.15148228) | HPP and PEF microbial treatment effectiveness |
| [Product quality](https://doi.org/10.5281/zenodo.14886333) | Quality retention and storage stability |

Detailed source documentation, attribution and licensing information are available in [Data Sources](docs/data_sources.md).

## Data Engineering Pipeline

### 1. Data Ingestion

- Configuration-driven dataset acquisition
- Automated downloads from Zenodo
- Source file checksum verification
- ZIP archive extraction
- Protection against incomplete downloads

### 2. Data Transformation

- Excel and CSV processing
- Data type standardization
- Column normalization
- Missing value handling
- Source record preservation
- Parquet file generation
- Data quality validation

### 3. Cloud Storage and Data Warehouse

Original and transformed data are uploaded to Google Cloud Storage.

Validated Parquet datasets are loaded into ten BigQuery silver tables.

Warehouse validation verifies record counts and data types.

### 4. dbt Data Modeling

The analytical layer contains 32 dbt models:

| Model Layer | Number |
|---|---:|
| Staging models | 10 |
| Intermediate models | 1 |
| Dimension models | 4 |
| Fact models | 10 |
| Analytical marts | 7 |
| Total | 32 |

The project implements dimensional modeling, source validation, record reconciliation and analytical grain verification.

## Analytical Data Marts

| Data Mart | Purpose |
|---|---|
| mart_beverage_daily_performance | Production and operating performance |
| mart_beverage_downtime | Recorded downtime analysis |
| mart_yeast_experiment_performance | Experiment-level fermentation outcomes |
| mart_yeast_process_monitoring | Hourly fermentation sensor analysis |
| mart_microbial_treatment_effectiveness | Microbial log reduction analysis |
| mart_product_quality_retention | Treatment and storage retention |
| mart_data_quality | Data quality diagnostics |

## Pipeline Orchestration

Apache Airflow orchestrates the complete data engineering workflow using Docker containers.

The four transformation tasks execute in parallel after source data acquisition and verification.

The workflow then performs:

1. Silver data validation
2. Google Cloud Storage upload
3. BigQuery loading
4. Warehouse validation
5. dbt model building and testing

All ten tasks completed successfully in the recorded end-to-end pipeline execution.

The pipeline is configured for manual execution.

![Successful Airflow Pipeline](docs/images/airflow_pipeline_success.png)

## Power BI Dashboards

### 1. Beverage Manufacturing

Production volumes, package sizes, operating efficiency and recorded downtime.

![Beverage Manufacturing](dashboards/beverage_manufacturing.png)

### 2. Yeast Cultivation

Experiment coverage, yeast viability and fermentation process monitoring.

![Yeast Cultivation](dashboards/yeast_cultivation.png)

### 3. Food Safety

Experimental microbial reduction across HPP and PEF treatment groups.

![Food Safety](dashboards/food_safety.png)

### 4. Product Quality

Treatment effectiveness, quality retention and storage stability.

![Product Quality](dashboards/product_quality.png)

### 5. Data Quality and Reliability

Data validation results, source inconsistencies and investigation priorities.

![Data Quality](dashboards/data_quality_reliability.png)

The Power BI project file is available in the dashboards directory.

## Key Business Findings

### Beverage Manufacturing

- Total recorded production: 212,358 liters
- Total units produced: 60,888
- Calculated operating efficiency: 42.66%
- Total recorded downtime: 131.90 hours

Operating efficiency represents operating time divided by monitored time, not overall equipment effectiveness (OEE).

### Yeast Cultivation

- 52 cultivation experiments
- 443,707 inline sensor records
- 535 offline laboratory records
- Average final yeast viability: 89.03%

### Food Safety

- 30 experimental treatment groups
- 14 HPP treatment groups
- 16 PEF treatment groups
- 3 distinct juice types

Observed treatment results are experimental findings and do not establish commercial food safety or regulatory compliance.

### Product Quality

- 4,666 quality measurements
- 77 quality indicators
- 4 processing methods
- 6 quality categories
- 612 valid untreated-baseline retention comparisons
- 609 valid storage retention comparisons

### Data Quality

- 16 source-level diagnostic checks
- 7 passed checks
- 9 checks requiring investigation

The detailed results and interpretations are available in [Business Questions and Answers](docs/business_insights.md).

## Testing and Data Reliability

The project implements multiple validation layers:

- Source checksum verification
- Transformed dataset validation
- Warehouse record count and data type validation
- dbt source and model tests
- Fact and analytical record reconciliation
- Analytical grain validation
- Source data quality diagnostics

All 33 dbt tests passed during the recorded successful pipeline execution.

The 16 source-level diagnostic checks are separate from the dbt tests. Source inconsistencies are documented rather than silently corrected.

## Continuous Integration

The GitHub Actions workflow is configured to perform:

- Python syntax validation
- JSON configuration validation
- Dependency installation and checks
- dbt project parsing

A manually triggered workflow also supports source data acquisition, transformation and silver data validation.

Cloud-dependent execution is performed separately through the authenticated pipeline environment.

## Repository Structure

```text
food-manufacturing-data-engineering/
|
|-- .github/workflows/
|-- config/
|-- dashboards/
|-- dbt/
|   |-- models/
|   |   |-- staging/
|   |   |-- intermediate/
|   |   |-- marts/
|   |       |-- dimensions/
|   |       |-- facts/
|   |-- tests/
|-- docs/
|   |-- images/
|   |-- business_insights.md
|   |-- data_sources.md
|-- ingestion/
|-- orchestration/
|   |-- dags/
|   |-- Dockerfile
|   |-- docker-compose.yaml
|-- tests/
|-- transformation/
|-- warehouse/
|-- .gitignore
|-- requirements.txt
|-- requirements-dbt.txt
|-- README.md
```

## Reproducing the Project

### Prerequisites

- Python 3.12
- Google Cloud project
- Google Cloud Storage and BigQuery
- Google Cloud CLI and Application Default Credentials
- Docker and Docker Compose
- Power BI Desktop for dashboard exploration

### Local Data Processing

Create and activate a Python virtual environment and install the project dependencies.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Download, transform and validate the source datasets.

```powershell
python ingestion/download_data.py
python transformation/transform_beverage.py
python transformation/transform_yeast.py
python transformation/transform_microbial.py
python transformation/transform_quality.py
python tests/validate_silver.py
```

### Cloud Warehouse

Configure your own Google Cloud project, storage bucket,
BigQuery datasets and authentication before executing
the cloud-dependent scripts.

```powershell
python ingestion/upload_to_gcs.py
python warehouse/load_bigquery.py
python tests/validate_warehouse.py
```

### dbt

Use a separate virtual environment for dbt.

```powershell
python -m venv .venv-dbt
.\.venv-dbt\Scripts\Activate.ps1
pip install -r requirements-dbt.txt
dbt build --project-dir dbt --profiles-dir dbt
```

The dbt profile must be configured for your own Google Cloud environment.

### Airflow

The orchestration directory contains the Dockerfile,
Docker Compose configuration and Airflow DAG required
to execute the end-to-end pipeline.

Local environment variables, authentication credentials
and generated runtime files are excluded from version control.

## Project Limitations

- Source datasets originate from independent studies and operational contexts.
- Experimental results do not establish causal relationships.
- Missing measurements and unsupported retention ratios remain null.
- Source data inconsistencies are preserved and documented.
- Cloud configuration and authentication are required for reproduction.
- The project is a data engineering portfolio implementation, not a production food safety certification system.

## Author

Timothy Opaluwa

Data Engineering | Python | SQL | Cloud Data Platforms | Business Intelligence

[GitHub Profile](https://github.com/Timothy-Opaluwa)

