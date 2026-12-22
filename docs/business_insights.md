# Business Questions and Analytical Insights

## Food Manufacturing Data Engineering

This document presents data-driven answers to business
questions using the validated BigQuery Gold analytical marts.

All findings are based on real-world industrial or experimental
datasets. The four analytical domains represent distinct
datasets and should not be interpreted as observations from
one integrated manufacturing facility.

## 1. Beverage Manufacturing

### Question 1: What is the overall production performance?

The dataset contains 59 daily operation records across
56 observed production dates between 22 July 2022
and 10 February 2023.

- Total production: 212,358 liters
- Total units produced: 60,888
- Total monitored time: 238.65 hours
- Total operating time: 101.81 hours
- Operating efficiency: 42.66%

Business insight:

The recorded operating time represents approximately
42.66% of monitored time. This indicates an opportunity
to investigate operational interruptions and utilization.

This metric is operating efficiency, not Overall Equipment
Effectiveness (OEE).

### Question 2: Which package size contributes the most volume?

| Package Size | Units Produced | Liters Produced | Volume Share |
|---|---:|---:|---:|
| 3 liters | 46,041 | 138,123 | 65.04% |
| 5 liters | 14,847 | 74,235 | 34.96% |

Business insight:

The 3-liter package contributed the largest share of
recorded production volume. This information can support
packaging inventory planning and production scheduling.

Production volume does not necessarily represent customer
demand, sales revenue or profitability.

### Question 3: Which production dates achieved the highest output?

| Date | Units Produced | Liters Produced |
|---|---:|---:|
| 2022-12-21 | 2,148 | 10,740 |
| 2022-07-22 | 2,849 | 8,547 |
| 2022-12-13 | 1,394 | 6,970 |
| 2022-07-26 | 2,243 | 6,729 |
| 2022-10-25 | 1,973 | 5,919 |

Business insight:

21 December 2022 recorded the highest observed daily
production volume at 10,740 liters.

Comparing high-output dates with lower-output dates may
help identify operational improvement opportunities.

The dataset does not provide complete continuous daily
coverage for the entire calendar period.

### Question 4: How much recorded downtime occurred?

- Total downtime events: 1,388
- Total recorded downtime: 131.90 hours
- Average event duration: 5.70 minutes
- Longest event: 349.83 minutes
- Events outside production date range: 18

Business insight:

The combination of numerous recorded interruptions and
a long maximum event duration supports further investigation
of operational interruptions and maintenance priorities.

Recorded downtime events and monitored pause time have
different source coverage and must not be treated as
interchangeable metrics.

### Analytical sources

- mart_beverage_daily_performance
- mart_beverage_downtime
- Beverage Manufacturing Power BI dashboard


## 2. Yeast Cultivation and Fermentation

### Question 5: What is the overall scale of the yeast cultivation experiments?

| Metric | Result |
|---|---:|
| Total experiments | 52 |
| Cultivation scales | 2 |
| Inline sensor records | 443,707 |
| Offline laboratory records | 535 |
| Average final viability | 89.03% |

Business insight:

The combination of continuous sensor monitoring and laboratory
measurements supports detailed fermentation process analysis
and the investigation of cultivation performance.

### Question 6: How does yeast viability vary by cultivation scale?

| Cultivation Scale | Experiments | Initial Viability (%) | Final Viability (%) | Change (Percentage Points) |
|---|---:|---:|---:|---:|
| Pilot-scale | 4 | 71.29 | 82.18 | 10.88 |
| Small-scale | 48 | 75.67 | 89.60 | 13.93 |

Business insight:

Both cultivation scales demonstrated an improvement in
average yeast viability between the initial and final
measurements.

Small-scale experiments recorded higher average final
viability. However, differences in sample sizes and
experimental conditions prevent a causal conclusion
about cultivation scale.

### Question 7: How do fermentation outcomes vary by cultivation scale?

| Cultivation Scale | Experiments | Average Final Fermentation Degree (%) | Average Final Alcohol (% w/w) | Average Monitoring Duration (h) |
|---|---:|---:|---:|---:|
| Pilot-scale | 4 | 40.50 | 1.33 | 72.05 |
| Small-scale | 48 | 49.31 | 2.82 | 74.09 |

Business insight:

Small-scale experiments recorded higher average final
fermentation degree and alcohol content.

These findings provide a starting point for investigating
fermentation conditions and process scale-up performance.

The results represent experiment-level averages and
observed endpoints rather than standardized experimental
conditions or proof of superior cultivation methods.

### Analytical sources

- mart_yeast_experiment_performance
- mart_yeast_process_monitoring
- Yeast Cultivation Power BI dashboard


## 3. Food Safety and Microbial Treatment

### Question 8: How does observed microbial log reduction vary by processing method and juice type?

| Processing Method | Juice Type | Treatment Groups | Minimum Log Reduction | Maximum Log Reduction |
|---|---|---:|---:|---:|
| HPP | Raspberry | 6 | 5.25 | 5.44 |
| HPP | Sour cherry | 8 | 0.60 | 5.49 |
| PEF | Cherry | 8 | 1.66 | 5.11 |
| PEF | Raspberry | 8 | 1.72 | 5.02 |

Business insight:

The observed microbial reduction varied across treatment
groups, processing methods and juice types.

The results support the investigation of processing
conditions and their relationship with microbial
inactivation.

HPP results originate from published experimental
summaries, while PEF results are calculated from
source replicate measurements.

### Question 9: Which observed treatment conditions achieved the highest microbial log reduction within each method and juice type?

| Method | Juice Type | Sample Code | Mean Log Reduction | Standard Deviation | Replicates |
|---|---|---|---:|---:|---:|
| HPP | Raspberry | RB HP 1.2 | 5.44 | 0.15 | 3 |
| HPP | Sour cherry | CH HP 3.2 | 5.49 | 0.10 | 2 |
| PEF | Cherry | CH PF 22.120 | 5.11 | 0.10 | 2 |
| PEF | Raspberry | RB PF 22.120 | 5.02 | 0.13 | 2 |

Observed treatment conditions:

- HPP raspberry: 400 MPa, 6 minutes.
- HPP sour cherry: 600 MPa, 4 minutes.
- PEF cherry: 22 kV/cm, 120 kJ/L.
- PEF raspberry: 22 kV/cm, 120 kJ/L.

Business insight:

Identifying the highest observed microbial reductions
within each experimental group supports further process
development and treatment evaluation.

These findings are limited to the available experimental
conditions and small replicate counts. They do not
establish optimal treatment parameters, regulatory
compliance or commercial food safety.

Cherry and sour cherry are retained as distinct source
categories.

### Analytical sources

- mart_microbial_treatment_effectiveness
- Food Safety Power BI dashboard


## 4. Product Quality and Storage Stability

### Question 10: What is the overall coverage of the product quality dataset?

| Metric | Result |
|---|---:|
| Total quality measurements | 4,666 |
| Quality indicators | 77 |
| Processing methods | 4 |
| Quality categories | 6 |
| Aggregated analytical records | 1,232 |

Business insight:

The dataset supports the investigation of food processing
performance and quality changes during storage across
multiple quality indicators and processing technologies.

### Question 11: How does cyanidine-3-glucoside retention change during storage across processing methods?

Measurement unit: mg/kg.

| Processing Method | Day 0 Retention (%) | Day 30 Retention (%) | Day 60 Retention (%) |
|---|---:|---:|---:|
| HPP | 100.00 | 29.22 | 8.15 |
| PEF | 100.00 | 66.08 | 0.00 |
| Thermal | 100.00 | 13.53 | 9.88 |
| Ohmic | N/A | N/A | N/A |

Business insight:

PEF recorded the highest relative storage retention
at day 30 among methods with valid comparisons,
while thermal processing recorded the highest
relative retention at day 60.

Ohmic storage retention is undefined because its
treated day-zero baseline is zero.

Storage retention is calculated relative to each
processing method's treated day-zero baseline.

Relative retention must not be confused with absolute
measurement concentration or retention relative to
the untreated baseline.

These results apply to the selected quality indicator
and do not establish overall processing superiority,
commercial shelf life or food safety.

### Question 12: Which quality categories have valid retention comparisons?

| Quality Category | Analytical Records | Valid Treatment Comparisons | Valid Storage Comparisons |
|---|---:|---:|---:|
| Anthocyanins | 64 | 48 | 45 |
| Aroma | 304 | 0 | 0 |
| Colour | 80 | 0 | 0 |
| Enzymes | 32 | 0 | 0 |
| Polyphenols | 624 | 468 | 468 |
| Vitamins | 128 | 96 | 96 |
| Total | 1,232 | 612 | 609 |

Business insight:

Valid retention comparisons are available for
anthocyanins, polyphenols and vitamins.

Retention ratios are restricted to scientifically
appropriate measurements with documented units,
valid baselines and acceptable data quality.

Undefined or unsupported comparisons remain null
rather than being represented as zero.

This prevents misleading comparisons and improves
the reliability of downstream business reporting.

### Analytical sources

- mart_product_quality_retention
- Product Quality Analytics Power BI dashboard


## 5. Data Quality and Reliability

### Question 13: What proportion of data quality checks passed?

| Metric | Result |
|---|---:|
| Total quality checks | 16 |
| Passed checks | 7 |
| Checks requiring review | 9 |
| Quality check pass rate | 43.75% |

Business insight:

The data quality monitoring system identifies and
documents source-level inconsistencies instead of
silently removing or modifying problematic records.

The pass rate represents diagnostic checks, not the
percentage of reliable records in the entire dataset.

These diagnostic checks are separate from the
structural and reconciliation tests used to validate
the data engineering pipeline.

### Question 14: Which source datasets require the most data quality investigation?

| Dataset | Total Checks | Passed | Review Required | Pass Rate (%) |
|---|---:|---:|---:|---:|
| Beverage bottling | 7 | 2 | 5 | 28.57 |
| Product quality | 4 | 2 | 2 | 50.00 |
| Yeast cultivation | 2 | 0 | 2 | 0.00 |
| Microbial kinetics | 3 | 3 | 0 | 100.00 |

Business insight:

Beverage bottling recorded the highest number of
diagnostic checks requiring review.

Both yeast cultivation checks identified missing
laboratory measurements. However, each affected
only 0.37% of the offline laboratory records.

Microbial kinetics passed all three implemented
diagnostic checks.

Different datasets have different check coverage,
so pass rates should not be interpreted as a
universal ranking of dataset reliability.

### Question 15: What are the identified data quality issues?

| Dataset | Issue | Total Records | Affected Records | Issue Rate (%) |
|---|---|---:|---:|---:|
| Beverage bottling | Daily time balance mismatch | 59 | 30 | 50.85 |
| Product quality | Observations with treatment label conflicts | 334 | 33 | 9.88 |
| Product quality | Treatment label conflicts | 4,666 | 306 | 6.56 |
| Beverage bottling | Production periods without operations | 272 | 13 | 4.78 |
| Beverage bottling | Rows sharing hourly operation keys | 265 | 6 | 2.26 |
| Beverage bottling | Downtime outside production date range | 1,388 | 18 | 1.30 |
| Beverage bottling | Operation periods without production | 262 | 3 | 1.15 |
| Yeast cultivation | Missing fermentation degree | 535 | 2 | 0.37 |
| Yeast cultivation | Missing original gravity | 535 | 2 | 0.37 |

Business insight:

Daily operation time balance inconsistencies represent
an important investigation priority because they affect
30 of the 59 daily operation records.

Treatment label conflicts require source verification
before affected measurements are used for treatment
performance comparisons.

Missing laboratory measurements remain null to avoid
introducing fabricated values.

Issue rates are calculated using the relevant record
grain for each check. Affected records and issue rates
must not be added across checks because their
denominators differ and affected records may overlap.

### Analytical sources

- mart_data_quality
- Data Quality and Reliability Power BI dashboard

## Conclusion

This project demonstrates how an end-to-end data
engineering pipeline can transform independent
real-world food manufacturing and experimental
datasets into validated, analysis-ready data models
and interactive business intelligence dashboards.

The documented findings support operational analysis,
fermentation monitoring, microbial treatment evaluation,
product quality assessment and data quality investigation.

All findings are limited to the available source data
and experimental conditions.

