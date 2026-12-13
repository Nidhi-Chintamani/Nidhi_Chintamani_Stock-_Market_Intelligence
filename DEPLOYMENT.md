# Public Dashboard Deployment

The dashboard can be published as a read-only educational research demo. It does not place orders and should not be presented as personalised investment advice.

Project owner: Nidhi Chintamani  
Institution: Indian Institute of Quantitative Finance  
Course: Capstone Project

## Before publishing

1. Remove personal files, local notebooks, `.venv/`, `.DS_Store`, and any credentials.
2. Keep `requirements.txt`, `app.py`, `src/`, `config/`, and the generated `data/reports/` and `data/processed/features/` artifacts.
3. Add the author's name, project date, and institution to the report or landing page.
4. Check that the public repository contains no API keys or private data.
5. Keep the Yahoo Finance data source and research disclaimer visible.

The current generated data is approximately 40 MB. It is small enough for a normal repository in most cases, but it can also be regenerated during development with the pipeline in `README.md` if repository size becomes a concern.

## Local production check

Run from the repository root:

```bash
python -m pip install -r requirements.txt
python -m py_compile app.py
python -m pytest -q
streamlit run app.py
```

The app uses paths relative to its own repository directory, so it does not depend on the developer's home folder.

## Hosting settings

For a Streamlit-compatible host, use:

- Main file: `app.py`
- Python dependency file: `requirements.txt`
- No secrets are required by the current read-only dashboard.

If a host asks for a Python version, use the same major and minor version used during testing. Do not commit the local `.venv/` directory.

## Render alternative

This repository includes `render.yaml` for Render. Render's free web-service plan provides a public `onrender.com` URL, but free services may be suspended during unusually high traffic and may take time to wake after inactivity. The deployment steps are:

1. Push the repository to your GitHub account.
2. Sign in to Render and create a new Blueprint or Web Service from the repository.
3. Let Render use `render.yaml`, or set the build command to `pip install -r requirements.txt` and the start command to `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true`.
4. Deploy and open the generated public URL.

Render documentation: https://render.com/docs/free

## After publishing

- Confirm the overview, stock explorer, portfolio lab, and explainability tabs load.
- Test the profile, ticker, threshold, and portfolio controls.
- Confirm CSV downloads work.
- Confirm the disclaimer appears on the page.
- Do not add live brokerage credentials until authentication, monitoring, order controls, and loss limits have been reviewed separately.
