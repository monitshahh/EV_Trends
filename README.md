# Electric Vehicle Adoption Trends

An exploratory data analysis and baseline forecasting project examining electric vehicle population records by model year, region, manufacturer, model, vehicle type and electric range.

## Project overview

- Inspect missing values, duplicate records and dataset structure.
- Select relevant fields and standardize categorical values.
- Compare county and manufacturer counts, vehicle types and popular models.
- Visualize model-year distributions and average electric range.
- Fit a simple linear regression to model-year counts and extrapolate for 2026–2030.

## Technologies

Python, Jupyter Notebook, pandas, NumPy, Matplotlib and scikit-learn.

## Repository contents

| File | Purpose |
| --- | --- |
| [Course_Project (2).ipynb](Course_Project%20%282%29.ipynb) | Main analysis, explanations, visualizations and regression |
| [Course_Project.ipynb](Course_Project.ipynb) | Earlier exploratory notebook |
| `Smaller_Electric_Vehicle_Population_Data (1).csv` | Included dataset file |

## Run locally

1. Clone this repository and open its directory.
2. Install the Python dependencies:

   ```bash
   python -m pip install jupyter pandas numpy matplotlib scikit-learn
   ```

3. The notebooks currently reference `Electric_Vehicle_Population_Data.csv`, which differs from the included CSV filename. Update the notebook's `pd.read_csv` path to the included file if its columns match, or supply the original dataset.
4. Launch `jupyter notebook` and open the main notebook. Run the cells in order.

## Interpretation and limitations

The model is an educational baseline, not a validated market forecast. Model-year counts are not the same as annual registrations, sales or historical adoption totals. A linear extrapolation does not account for policy, infrastructure or other external factors. The notebooks have not been rerun as part of this documentation update, and saved outputs may reflect a different dataset version.

Course project; consult the original proposal and notebook for context. No claim is made that the analysis represents the entire EV market.
