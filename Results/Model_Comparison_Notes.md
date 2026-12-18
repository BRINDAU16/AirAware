# AirAware model comparison

These values were read from the completed Altair AI Studio Auto Model run on `city_day_complete_cases` (16,010 rows, no missing values in the target or six selected inputs). AQI was selected as the prediction target. The six inputs were PM2.5, PM10, NO2, SO2, CO, and O3. City and Date were excluded; AQI_Bucket was not present. Generalized Linear Model, Decision Tree, and Random Forest were the only enabled model types.

| Model | MAE (mean ± displayed spread) | RMSE (mean ± displayed spread) | R² |
|---|---:|---:|---:|
| Linear Regression (Generalized Linear Model) | 21.544 ± 0.283 | 33.733 ± 2.938 | Not reported |
| Decision Tree Regression | 19.035 ± 0.693 | 32.461 ± 2.391 | Not reported |
| Random Forest Regression | 18.323 ± 0.492 | 31.231 ± 2.505 | Not reported |

Lower MAE and RMSE are better. Random Forest has the lowest displayed mean on both, so it is the current leader on these two metrics. AI Studio did not report R² in this performance view. The run's exact split/fold strategy is not verified, so describe these as Auto Model internal validation results, not a separately configured holdout test. The displayed spread is preserved from the UI; do not call it a confidence interval unless AI Studio documents its meaning for this run.

The complete-case filter retains 16,010 of 29,531 original rows (54.2%) and 16,010 of 24,850 target-present rows (64.4%). This can introduce selection bias toward better monitored city-days. Disclose this limitation when presenting the scores. The comparison is saved in the AI Studio Local Repository as `//Local Repository/AirAware_CompleteCases_ThreeModel_Results`.

## Process and model artifact

The process file `RapidMiner/AirAware_AQI_Prediction.rmp` was opened and run in AI Studio using `city_day_complete_cases`. Its Random Forest performance output reproduced the displayed Auto Model means: RMSE 31.231 and MAE 18.323. The fitted Random Forest production model was stored in that AI Studio installation's Local Repository as `//Local Repository/AirAware_Random_Forest_Production_Model`. The Local Repository is on this laptop and is separate from the shared output folder; the `.rmp` file does not bundle the model object.

## Remaining evaluation limitation

R² is still unavailable. The Auto Model comparison view did not offer it, and the process result exposed here did not provide validation predictions in a form that could be verified for an R² calculation. Do not substitute correlation squared. The exact Auto Model split/fold strategy was also not verified, so report these as AI Studio Auto Model internal validation results rather than a specified holdout or cross-validation protocol. The displayed `±` spread is copied from AI Studio; its statistical meaning for this run was not confirmed.

This process and stored model demonstrate a working AI Studio result, but Mendix/API deployment is not part of this RapidMiner completion. The stored model remains local to this AI Studio setup.
