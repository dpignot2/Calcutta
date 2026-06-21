# Forecast Model Scoreboard

_Ranking weights — 13-15mo window: 40%, out-of-sample: 25%, stability across origins: 20%, prediction-interval quality (WQL): 15%. Lower is better for all metrics._

## Consumer Electronics · Gadgets — North

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     1.86 |           1.46 |        2.92 |       0.6  |        1.68 |                       0.31 |                  1.05 |          92.22 |              1.64 |          5 |         1   |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     1.91 |           1.91 |        3.59 |       0.74 |        1.41 |                       0.81 |                  1.24 |          87.78 |              2.17 |          5 |         2   |
|      3 | Seasonal Naive   | Baseline | lag12                        |                     3.04 |          -3.04 |        5.36 |       1.1  |       -2.82 |                       0.88 |                  1.97 |          54.44 |              1.42 |          5 |         3.4 |
|      4 | Holt-Winters ETS | ETS      | trend, seasonality           |                     3.48 |           3.06 |        4.71 |       0.97 |        2.69 |                       1.16 |                  1.72 |          86.67 |              2.23 |          5 |         3.6 |

## Consumer Electronics · Gadgets — South

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     3.43 |           3.43 |        3.02 |       0.63 |        1.56 |                       0.45 |                  1.01 |          94.44 |              1.73 |          5 |         1.4 |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     2.65 |           2.09 |        3.02 |       0.63 |        0.87 |                       0.49 |                  1.11 |          94.44 |              1.97 |          5 |         1.6 |
|      3 | Seasonal Naive   | Baseline | lag12                        |                     4.16 |          -4.16 |        5.27 |       1.1  |       -3.91 |                       0.53 |                  1.89 |          54.44 |              1.34 |          5 |         3.4 |
|      4 | Holt-Winters ETS | ETS      | trend, seasonality           |                     4.27 |           4.27 |        5.09 |       1.06 |        3.17 |                       0.54 |                  1.77 |          84.44 |              2.55 |          5 |         3.6 |

## Consumer Electronics · Widgets — North

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     2.23 |           1.37 |        3.21 |       0.87 |        0.61 |                       0.28 |                  1.13 |          85.56 |              1.71 |          5 |         1   |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     3.02 |           0.92 |        3.83 |       1.04 |        0.87 |                       0.47 |                  1.32 |          84.44 |              1.99 |          5 |         2.2 |
|      3 | Holt-Winters ETS | ETS      | trend, seasonality           |                     3.75 |           3.75 |        4.81 |       1.31 |        3.7  |                       0.29 |                  1.69 |          87.78 |              2.24 |          5 |         3.2 |
|      4 | Seasonal Naive   | Baseline | lag12                        |                     4.05 |          -3.94 |        4.34 |       1.18 |       -2.72 |                       0.5  |                  1.54 |          64.44 |              1.34 |          5 |         3.6 |

## Consumer Electronics · Widgets — South

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     2.21 |           2.21 |        3.23 |       0.63 |        1.5  |                       0.41 |                  1.14 |          91.11 |              1.7  |          5 |         1.2 |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     2.89 |           2.31 |        3.32 |       0.65 |        1.26 |                       0.36 |                  1.2  |          93.33 |              1.7  |          5 |         1.8 |
|      3 | Seasonal Naive   | Baseline | lag12                        |                     3.48 |          -2.92 |        5.86 |       1.15 |       -4.22 |                       0.68 |                  2.18 |          46.67 |              1.51 |          5 |         3.4 |
|      4 | Holt-Winters ETS | ETS      | trend, seasonality           |                     3.64 |           3.45 |        5.46 |       1.07 |        2.28 |                       0.91 |                  1.79 |          84.44 |              2.54 |          5 |         3.6 |

## Industrial · Sprockets — North

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     1.76 |           0.23 |        2.97 |       0.54 |        0.36 |                       0.48 |                  1.06 |          92.22 |              1.71 |          5 |         1.4 |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     2.79 |           1.19 |        3.78 |       0.69 |        1.38 |                       0.98 |                  1.33 |          90    |              1.89 |          5 |         2.8 |
|      3 | Seasonal Naive   | Baseline | lag12                        |                     2.58 |          -2.58 |        6.76 |       1.23 |       -3.27 |                       0.38 |                  2.56 |          40    |              1.3  |          5 |         2.8 |
|      4 | Holt-Winters ETS | ETS      | trend, seasonality           |                     4.33 |           4.33 |        4.74 |       0.87 |        1.8  |                       0.37 |                  1.63 |          88.89 |              2.48 |          5 |         3   |

## Industrial · Sprockets — South

|   Rank | Model            | Type     | Features                     |   Window WAPE% (13-15mo) |   Window Bias% |   OOS WAPE% |   OOS MASE |   OOS Bias% |   OOS WAPE std (stability) |   OOS WQL% (quantile) |   PI coverage% |   In-sample WAPE% |   #Origins |   Composite |
|-------:|:-----------------|:---------|:-----------------------------|-------------------------:|---------------:|------------:|-----------:|------------:|---------------------------:|----------------------:|---------------:|------------------:|-----------:|------------:|
|      1 | GBM (LightGBM)   | ML       | lag1, lag12, calendar, promo |                     2.14 |           1.49 |        3.45 |       0.73 |        1.44 |                       0.45 |                  1.17 |          87.78 |              1.72 |          5 |        1.25 |
|      2 | SARIMA           | SARIMA   | ar, seasonal_diff            |                     2.6  |           2.6  |        3.42 |       0.72 |        1.8  |                       0.51 |                  1.2  |          93.33 |              1.79 |          5 |        1.75 |
|      3 | Holt-Winters ETS | ETS      | trend, seasonality           |                     4.58 |           4.44 |        5.63 |       1.19 |        3.28 |                       0.51 |                  1.84 |          81.11 |              2.29 |          5 |        3    |
|      4 | Seasonal Naive   | Baseline | lag12                        |                     4.78 |          -4.78 |        5.82 |       1.23 |       -2.83 |                       0.52 |                  2.15 |          52.22 |              1.43 |          5 |        4    |
