# SaaS Growth Analytics Dashboard 📈

An interactive **KPI analytics & forecasting dashboard** built with Streamlit +
Plotly. It tracks the core growth metrics of a fictional SaaS product —
**MRR, active customers, net revenue retention, churn** — and projects revenue
forward with a built-in forecast.

> **All data is synthetic** and generated locally — it represents a fictional
> product ("Nimbus") and no real company. This is a portfolio demonstration of
> BI dashboarding and KPI forecasting.

**▶️ Live demo:** _add your Streamlit Community Cloud URL here after deploying_

## What it demonstrates

- **Executive KPI cards** with month-over-month deltas (MRR, customers, NRR, churn)
- **KPI forecasting** — MRR projected forward via linear trend + seasonal adjustment
- **Rich, interactive visuals** — revenue trend & forecast, new-vs-churned customers,
  NRR trend, MRR by plan, acquisition by channel, customers by region
- **Clean, modern UI** — custom theming, carded layout, cohesive palette
- Clear separation of concerns: data generation, forecasting, and presentation,
  with **unit-tested** pure logic

## Screenshots

> 📸 *Add a screenshot of the running dashboard here — it's what recruiters see first.*

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The app opens at http://localhost:8501.

## Deploy free (public link for your CV / LinkedIn)

1. Push this repo to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io), sign in with GitHub.
3. **New app** → pick this repo → main file `streamlit_app.py` → **Deploy**.
4. You get a public URL like `https://<app-name>.streamlit.app` — paste it into
   the **Live demo** line above and into your LinkedIn **Featured** section.

## Tests

```bash
pip install pytest
pytest
```

## Project layout

```
streamlit_app.py     # dashboard UI (Streamlit + Plotly), custom-themed
src/
  data.py            # deterministic synthetic SaaS data generator
  forecast.py        # linear + seasonal forecasting (pure, tested)
tests/
  test_forecast.py
  test_data.py
.streamlit/config.toml
```

## License

MIT. Portfolio demonstration of BI + KPI forecasting.
