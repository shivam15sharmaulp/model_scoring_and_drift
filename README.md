# Monitoring machine learning models in production

In this tutorial, we will learn how to monitor machine learning models in production using an open-source framework called [Evidently](https://github.com/evidentlyai/evidently). In their own words - *"Evidently helps analyze and track data and ML model quality throughout the model lifecycle. You can think of it as an evaluation layer that fits into the existing ML stack."*

Evidently helps in generating:
1. **Interactive visual reports** - Evidently has the ability to generate interactive dashboards (.html files) from the pandas dataframe or the .csv files. In general, 7 pre-built reports are available.
2. **Data and ML model profiling** - JSON profiles that can be integrated with tools like Mlflow and Airflow.
3. **Real time monitoring** - Evidently's monitors collect data and model metrics from a deployed ML service. This functionality can be used to build live dashboards.

Checkout [this README](https://github.com/evidentlyai/evidently/blob/main/README.md) to learn more about Evidently.

### Model Scoring and Model Drift

We will be using the [UCI Bike Sharing Dataset](https://archive.ics.uci.edu/ml/datasets/bike+sharing+dataset) and work with a Regression model deployed on Heroku. Our focus is going to be on **data drift** which is a type of model drift. Evidently will help us with the following
1. **Model Quality** - Evaluate model quality using performance metrics and track when/where the model fails.
2. **Data Drift** - Run statistical tests to compare the input feature distribution and visualize the data drift (if any).
3. **Target Drift** - Assess how model predictions and target behavior change over time.
4. **Data Quality** - Get data health and dig deeper into feature exploration.

### How to check drift within a production model?

**Prerequisites** - 
1. Ensure that you have a Github and Heroku account.
2. Clone this repository - 
```bash
git clone https://github.com/udacity/cd0583-model-scoring-and-drift-using-evidently.git
```

**Repository Structure**

![Directory Tree](./images/tree.png)
- `generate_reports.py`: downloads the bike-sharing dataset, trains a regression model, and generates the Evidently HTML reports.
- `main.py`: FastAPI app that serves the generated reports and exposes a health check endpoint.
- `static/`: generated Evidently HTML dashboards.
- `Procfile`: command used by Heroku to run the FastAPI app.
- `requirements.txt`: Python dependencies.
- `runtime.txt`: Python runtime for Heroku.

### How the project works

The current implementation uses two entry points:

1. `generate_reports.py` handles the data and reporting pipeline.
2. `main.py` serves the generated HTML files through FastAPI.

The report-generation flow is:

1. Download the UCI Bike Sharing dataset.
2. Load the hourly data into a pandas dataframe.
3. Split the data into a reference window and later current windows.
4. Train a `RandomForestRegressor` on the reference window.
5. Generate predictions for the reference and current windows.
6. Use Evidently to create:
   - a regression performance report for the reference data and for weeks 1, 2, and 3
   - target drift reports for weeks 1, 2, and 3
   - data drift reports for weeks 1 and 2
7. Save the dashboards as HTML files in `static/`.

This repo does not store a pre-trained model artifact. The model is trained in memory each time `generate_reports.py` runs, then its predictions are used immediately to build the reports.

### Running locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate the Evidently reports:

```bash
python generate_reports.py
```

You can also run:

```bash
python main.py
```

When run directly, `main.py` triggers report generation as a convenience entry point.

Start the FastAPI app locally:

```bash
uvicorn main:app --reload
```

Useful routes:

- `/` serves the main regression performance dashboard from `static/index.html`
- `/reports` lists all generated report files
- `/target_drift_after_week1.html` and similar paths serve the other generated dashboards directly
- `/health` returns a simple health check response

### Deploying on Heroku

Heroku deploys this repo as a web app, not as a standalone static webpage. The app is started from the `Procfile` and runs:

```bash
uvicorn main:app --host=0.0.0.0 --port=${PORT}
```

That FastAPI app serves the generated HTML dashboards from `static/`.

Recommended deployment flow:

1. Generate the reports locally:

   ```bash
   python generate_reports.py
   ```

2. Commit the generated files in `static/`.
3. Push the repository to GitHub.
4. Create a Heroku app and connect it to your GitHub repository.
5. Deploy the `main` branch.

After deployment:

- `https://<your-app>.herokuapp.com/` shows the main regression dashboard
- `https://<your-app>.herokuapp.com/reports` lists all generated report files
- `https://<your-app>.herokuapp.com/target_drift_after_week1.html` opens a specific dashboard directly

Note: the current Heroku startup command serves the generated reports, but it does not generate them during dyno startup. Make sure the HTML files in `static/` are already present before deploying.