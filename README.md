# VOLNA ANALYTICS v2

Dashboard for comparing Volna branch ratings and review counts using 2GIS Places API.

## What's new
- Change journal records old/new values and detection timestamp.
- GitHub Actions scheduled collector runs every 15 minutes.
- CSV history is committed back to the repository.
- Dashboard pages: overview, branches, rating trends, change journal, settings.

## Setup
1. Fill `data/branches.csv` with actual branches and preferably exact 2GIS place IDs.
2. In GitHub repository: Settings → Secrets and variables → Actions → New repository secret.
   - Name: `TWOGIS_API_KEY`
   - Value: your 2GIS API key.
3. Ensure Actions are enabled and workflow permissions allow repository write access.
4. Run workflow once manually from Actions → VOLNA 2GIS monitoring → Run workflow.
5. In Streamlit Community Cloud, deploy `app.py`. Add the same `TWOGIS_API_KEY` to Streamlit Secrets for the manual refresh button.

## Important timing note
The journal records when the scheduled collector detected a difference, not the exact instant the value changed on 2GIS. GitHub scheduled workflows may start later than the requested cron time. This is periodic monitoring, not second-by-second push notifications.

## Data limitations
The standard Places API may provide rating and review-count statistics. Full review text is not guaranteed by this endpoint and can require separate API access/products. Check the exact response fields and access rights for your API key.

## Local run
```bash
pip install -r requirements.txt
streamlit run app.py
```
