
# Data Sources and Analytical Methodology

## 1. Overview

The Food Manufacturing Data Engineering project integrates
real-world industrial production data and experimental food
technology research data into a unified analytical platform.

The project addresses five complementary areas:

- Food Engineering
- Food Processing
- Food Safety
- Quality Management
- Process Automation

All datasets originate from publicly accessible research
repositories and are licensed under Creative Commons
Attribution 4.0 International (CC BY 4.0).

No synthetic or simulated datasets are used.

## 2. Industrial Beverage Bottling

### Source Information

**Title:** Industrial Production Time-Series Dataset from a
Beverage Bottling Line

**Authors:**
- Gabriel Augusto David
- Paulo Monteiro de Carvalho Monson
- Cristiano Soares Junior

**Publication date:** 2026-01-04

**DOI:** https://doi.org/10.5281/zenodo.18146866

**Source:** https://zenodo.org/records/18146866

**Licence:** CC BY 4.0

### Source Files

- production_raw.xlsx

### Data Coverage

- Hourly production volumes
- Daily operational summaries
- Production efficiency
- Operating and monitored time
- Operational pauses
- Machine downtime events

### Source Tables

| Worksheet | Rows |
|---|---:|
| processed_hourly | 272 |
| daily_operation_summary | 59 |
| hourly_operation_breakdown | 265 |
| downtime_event_log | 1388 |
| Total | 1984 |

### Analytical Applications

- Production throughput analysis
- Operational efficiency monitoring
- Downtime analysis
- Production volume trends
- Equipment utilisation analysis

## 3. Yeast Cultivation

### Source Information

**Title:** Dataset Based on Inline Monitoring and Offline
Analysis of Yeast Cultivations

**Authors:**
- Selina Uhlendorff
- Ruwen Fulek
- Jonas Eimler
- Jan Schneider
- Björn Frahm
- Miriam Pein-Hackelbusch

**Publication date:** 2026-09-27

**DOI:** https://doi.org/10.5281/zenodo.19690248

**Source:** https://zenodo.org/records/19690248

**Licence:** CC BY 4.0

### Source Files

- Dataset.zip
- 104 extracted CSV files
- 16 extracted Excel files

### Data Coverage

- Temperature
- pH measurements
- Dissolved oxygen and carbon dioxide
- Conductivity
- Agitation speed
- Cell density
- Cell viability
- Alcohol content
- Fermentation progress
- Osmolality

### Preliminary CSV Record Counts

| Data category | Files | Records |
|---|---:|---:|
| Inline monitoring | 52 | 443707 |
| Offline measurements | 52 | 535 |
| Total | 104 | 444242 |

The original Excel files are retained for provenance.
Overlapping observations must not be counted twice.

### Analytical Applications

- Fermentation process monitoring
- Process parameter analysis
- Sensor time-series analysis
- Yeast viability monitoring
- Comparison of inline and offline measurements
- Historical process anomaly detection

## 4. Microbial Kinetics

### Source Information

**Title:** Microbial Kinetics Dataset for High Pressure
Processing (HPP) and Pulsed Electric Field (PEF)
Treatments on Fruit Juices and Nectars

**Authors:**
- Darío Pavón Vargas
- Ngoc Quynh Anh Truong
- Alema Puzovic
- Andres Felipe Moreno Barreto
- Kristyna Simkova

**Publication date:** 2025-04-04

**DOI:** https://doi.org/10.5281/zenodo.15148228

**Source:** https://zenodo.org/records/15148228

**Licence:** CC BY 4.0

### Selected Source Files

- HPP_MicrobialCount_Cherry_Raspberry_Juice.xlsx
- PEF_MicrobialCount_Cherry_Raspberry_Juice.xlsx

### Data Coverage

- Fruit juice treatment types
- Processing pressure
- Treatment duration
- Electric field strength
- Specific energy
- Microbial counts
- Microbial log reductions
- Experimental repetitions

### Analytical Applications

- Microbial inactivation analysis
- Comparison of processing technologies
- Treatment effectiveness analysis
- Comparison of untreated and treated samples

Only experimental microbial count datasets and their
associated summaries are selected.

Separate modelling and simulation files are excluded.

## 5. Product Quality

### Source Information

**Title:** HiStabJuice WP5 Strawberry Nectar Pilot
Plant MultiTreatment Analysis

**Authors:**
- Darío Pavón Vargas
- Kristyna Simkova
- Andres Felipe Moreno Barreto
- Hassan Zia
- Helen Murray
- Alema Puzovic

**Publication date:** 2025-02-18

**DOI:** https://doi.org/10.5281/zenodo.14886333

**Source:** https://zenodo.org/records/14886333

**Licence:** CC BY 4.0

### Source Files

- Anthocyanins_Data.xlsx
- Aroma_Data.xlsx
- Color_Data.xlsx
- Enzymes_Data.xlsx
- Polyphenols_Data.xlsx
- Vitamins_Data.xlsx

### Data Coverage

- Vitamin concentrations
- Anthocyanin concentrations
- Polyphenol concentrations
- Aroma compounds
- Enzyme activity
- Colour parameters
- Processing treatments
- Storage duration

### Analytical Applications

- Nutrient retention analysis
- Product quality comparison
- Storage stability analysis
- Quality changes following processing
- Comparison of preservation technologies

## 6. Data Acquisition and Integrity

Source files are acquired from the official Zenodo
repository using published download URLs.

File integrity is verified by comparing downloaded
file MD5 checksums with published source checksums.

Dataset licences are verified using the official
Zenodo REST API.

Original source files are preserved without modification
in the raw data layer.

## 7. Data Transformation Principles

The pipeline applies the following principles:

- Standardised column naming
- Appropriate data types
- Source-specific schema handling
- Measurement unit preservation
- Missing value assessment
- Duplicate record assessment
- Experimental repetition preservation
- Source file identification
- Reproducible transformations
- Record count reconciliation

Missing measurements are not replaced with fabricated
values.

Exact numerical repetitions are not automatically treated
as erroneous duplicates.

## 8. Known Data Quality Considerations

The product quality workbooks contain different
header structures and measurement units.

Some compound names are repeated in the source headers.
Unique identifiers must preserve the identity of each
original source column.

The Anthocyanins workbook reports concentrations in mg/kg,
while the repository description indicates mg/L.

This discrepancy must be documented. No conversion is
performed without sufficient supporting information.

Treatment labels must be reconciled with experimental
sample codes before analytical aggregation.

## 9. Analytical Scope and Limitations

The four datasets originate from separate industrial
and research environments.

They do not represent a single manufacturing facility,
production line or continuous production process.

Independent datasets must not be joined using artificial
batch identifiers or unsupported relationships.

Historical sensor data supports retrospective process
monitoring rather than live equipment control.

Microbial treatment measurements support research and
analytical comparisons. They do not establish regulatory
compliance or certify commercial food safety.

The project is an educational data engineering
implementation and not a validated industrial control
or food safety management system.

## 10. Data Licensing and Attribution

All four source datasets are published under the Creative
Commons Attribution 4.0 International licence.

Licence reference:
https://creativecommons.org/licenses/by/4.0/

The project preserves attribution to original authors,
dataset titles, source URLs and publication identifiers.

Derived datasets retain source attribution and document
the transformations applied.

The licence covering project source code is separate
from the licences covering third-party datasets.

Original authors and institutions are not represented
as endorsing this project.
