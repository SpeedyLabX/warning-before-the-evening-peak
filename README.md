# Warning Before the Evening Peak

**Warning Before the Evening Peak: Health-Centred Air Quality Alerts in New Zealand and Australia**

SpeedyLabX · Paper companion · Published at AJCAI 2026

If a city could predict perfectly which days will break its daily PM2.5 limit, how much harmful exposure would its warnings still miss?

**About half.** Across the full monitoring records, 56.4% of above-guideline exposure in Canterbury and 50.2% in Melbourne fell on days whose average never passed the 25 µg/m³ trigger. Exposure here is measured at monitors, not for individual people.

<picture>
  <source media="(max-width: 640px)" srcset="figures/exposure-below-trigger-mobile.svg">
  <img src="figures/exposure-below-trigger.svg" width="760" alt="Two bars show the share of above-guideline PM2.5 exposure on days the daily trigger never flags: 56.4% in Canterbury over 25,345 station-days and 50.2% in Melbourne over 33,603 station-days.">
</picture>

Each bar is all exposure above 15 µg/m³ in one network's full hourly record. No model is involved, so better forecasting cannot shrink the lime share. Source: paper, Section 4.1.

[Read the paper](https://doi.org/10.1007/978-981-92-8964-6_70) · [View the poster](poster/evening-peak-poster.pdf) · [Score your own data](#quick-start) · [Published numbers](results/published_results.csv)

## Research and publication status

| Field | Status |
| --- | --- |
| Research stage | Completed for the published study |
| Publication status | Published online 6 December 2026 in *AI 2026: Advances in Artificial Intelligence* (AJCAI 2026), Springer, pp. 899–911 |
| Artifact scope | Poster, selected published numbers, and a small implementation of the exposure scores. **The study's training pipeline and processed data are not included.** |
| Last confirmed | 29 December 2026 |

## Research question and scope

Air-quality models are usually judged by how closely they track a measured concentration. A warning service has a different goal: people should breathe less polluted air. The paper asks how much exposure a warning can reach, what limits it, and what is worth improving first.

Timing is part of the problem. On an average winter day in Rangiora, Canterbury, PM2.5 falls to 6.3 µg/m³ in the early afternoon and reaches 33.9 by 9 pm. A daily average published the next morning describes air that has already been breathed.

- **Exposure:** the hourly concentration above the World Health Organization 24-hour guideline (15 µg/m³), summed over the day.
- **Exceedance day:** a day whose average passes the 25 µg/m³ trigger. Days with fewer than 18 valid hours are dropped.
- **Hourly records:** 8 Canterbury sites (2016–2026) and 23 Melbourne sites (2020–2025).
- **Time split:** train to the end of 2022, tune and calibrate on 2023, report from 2024 onward.

This is not a health impact assessment. It does not estimate personal exposure or avoided illness.

## Key findings

**The daily trigger sets the ceiling.** Raising the trigger from 25 to 30 µg/m³ increases the unreachable share to 68.9% in Canterbury and 62.4% in Melbourne. The paper also reports 52% (52.4% in Section 4.1). This page uses the full-record values, which were computed the same way for both networks.

**Weather forecasts help more as the lead time grows.** In Canterbury, adding archived weather forecasts to the same model raised exposure coverage on exceedance days in the test period (2024 onward). The gain came with more alerts: at three days, the alert rate rose from 6.5% to 8.7%.

| Lead time | Extra exposure covered |
| --- | ---: |
| 1 day | +0.7 points |
| 2 days | +7.1 points |
| 3 days | +14.9 points |

Only the three-day gain is larger than the roughly ten-point difference this study can resolve.

**Imported smoke is hard to see coming.** Using only the local pollution record, warnings in Melbourne catch far fewer bad days as the lead time grows (test period, 2024 onward).

| Exceedance days caught | 1 day ahead | 2 days ahead | 3 days ahead |
| --- | ---: | ---: | ---: |
| Canterbury | 46.9% | 43.4% | 41.4% |
| Melbourne | 62.1% | 33.6% | 2.9% |

**Not every explanation can be trusted.** In a deletion and insertion test, tree SHAP scored 0.201, while leave-one-out scored −0.021, close to a random ranking (−0.026).

**Limits.** Results rest on one held-out period. Differences smaller than about ten points are not resolved and should not be used to rank methods. Melbourne has no matching weather-forecast archive, so compare methods within each network, not between them.

## Repository layout

```text
poster/     AJCAI 2026 poster (PDF, web edition)
results/    Selected published numbers, with paper sections
figures/    Chart above, generated from results/
src/        Exposure scores from the paper's Equations 1 and 2
examples/   Small synthetic input files
scripts/    Figure generator
tests/      Hand-worked checks of the scores
```

## Quick start

You need Python 3.10 or later. There is nothing to install.

```bash
git clone https://github.com/SpeedyLabX/warning-before-the-evening-peak.git
cd warning-before-the-evening-peak
python3 src/exposure_coverage.py examples/synthetic_hourly.csv --warned examples/synthetic_warned.csv
```

Expected output:

```text
station-days               7
exceedance days            2
exposure_below_trigger     39.6%
day_recall                 50.0%
matched_exposure_coverage  51.7%
exposure_coverage          45.8%
precision                  50.0%
critical_success_index     33.3%
alert_rate                 28.6%
```

The example is one invented week in one invented town. It shows that the code runs, and is not evidence for the paper.

To score your own monitors, supply a CSV with `station`, `timestamp` (local standard time, one reading per clock hour) and `pm25` (µg/m³). The optional `--warned` file lists the warned days as `station` and `date`; each needs at least 18 valid hours. Change the limits with `--trigger` and `--guideline`.

## Reproduction

| What | Available here? |
| --- | --- |
| Compute the exposure scores on hourly data | Yes, with the command above |
| Check the scores against hand-worked cases | Yes: `python3 -m unittest discover -s tests` |
| Redraw the chart from the published numbers | Yes: `python3 scripts/build_figure.py` |
| Recompute the published numbers from raw records | No: the processed records are not included |
| Retrain the forecasting models | No: the training pipeline is not included |

The scoring code was written for this repository from the paper's definitions. It is not the code that produced the published results.

## Data and rights

- **Code, chart, results table and synthetic example:** [MIT License](LICENSE).
- **Poster:** © the authors. The MIT License does not cover it. The web edition replaces the contact emails with a link to the paper, points the QR code to the paper, and expands the map credit. The FPT University logo belongs to its owner.
- **Satellite map in the poster:** [EOxCloudless](https://cloudless.eox.at) by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2020), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The original labels were removed and redrawn, and the adapted map stays under the same license.
- **Monitoring and weather records:** not redistributed. The study used records from Environment Canterbury, the Melbourne monitoring network, [Land Air Water Aotearoa](https://www.lawa.org.nz), [OpenAQ](https://openaq.org), [Open-Meteo](https://open-meteo.com) and ERA5. Get them from the providers under their own terms.
- **Paper:** available from Springer; not included here.

## Citation and maintenance

Thu Le, Gia-Hung Nguyen Le, Gia-Bao Pham Hoang and Quoc Viet Huynh. FPT University, Ho Chi Minh City, Vietnam.

```bibtex
@inproceedings{le2026warning,
  title     = {Warning Before the Evening Peak: Health-Centred Air Quality Alerts in New Zealand and Australia},
  author    = {Le, Thu and Le, Gia-Hung Nguyen and Hoang, Gia-Bao Pham and Huynh, Quoc Viet},
  booktitle = {AI 2026: Advances in Artificial Intelligence},
  series    = {Lecture Notes in Computer Science},
  pages     = {899--911},
  year      = {2026},
  publisher = {Springer},
  doi       = {10.1007/978-981-92-8964-6_70}
}
```

Maintained by [SpeedyLabX](https://github.com/SpeedyLabX). Please report problems through GitHub Issues.
