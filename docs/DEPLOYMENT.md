# Deployment, backup and maintenance

The website is served by GitHub Pages from the docs folder. The demo app on Streamlit has not been deployed.

## 1. Project website (GitHub Pages)

```powershell
git init -b main
git add .
git commit -m "SpaceRAG 1.0"
gh repo create spacerag --public --source . --push
gh api repos/SanjaySrivastav56/spacerag/pages -X POST -f "source[branch]=main" -f "source[path]=/docs"
```

The expected address is `https://sanjaysrivastav56.github.io/spacerag/`. Open it on a phone and a computer before sharing it.

## 2. Public demo (Streamlit Community Cloud)

1. Sign in at https://share.streamlit.io with your GitHub account.
2. Create an app from the `spacerag` repository, branch `main`, file `app.py`, Python 3.13.
3. In the app's Secrets box, add the line `SPACERAG_DEMO = "1"`.
4. The first start downloads the documents and builds the index, so it takes several minutes.

Demo mode shows live search and saved benchmark answers. It does not run Ollama and does not accept uploads.

This demo has not been tested on Streamlit's servers. The host may not reach ISRO or NASA, or may run out of memory. Test the link before sharing it.

## Limits to know

| Service | Limit | Source |
|---|---|---|
| GitHub Pages | 1 GB site, soft limit of 100 GB traffic a month, not for running an online business | https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits |
| Streamlit Community Cloud | Sleeps after 12 hours without traffic, limits can change, local files are not a safe store | https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app |

Free services can change their rules or close. The website keeps working if the demo stops.

## Document rights

The repository holds source links and a download script, not the PDFs. NASA report records used here are marked for public use. ISRO's reuse policy could not be checked, so do not add ISRO files or large extracts to the repository without checking it.

The saved benchmark results contain short answers taken from the documents.

## Backup

- Code and website: the GitHub repository.
- Your uploaded PDFs: copy `data\uploads` and `data\index` to a safe place. They are never pushed to GitHub.

## Recovery

- Damaged or missing index: delete `data\index`, then run `python scripts\build_index.py`. Re-add your own uploads in the app.
- A source link stops working: update `data\catalog.json` and run `python scripts\download_documents.py`.
- Public demo broken: open the Streamlit dashboard and choose Reboot, or delete and create the app again from the same repository.

## Maintenance, every few months

1. Open the website and demo links.
2. Run `python -m pytest tests`.
3. Run `python scripts\run_benchmark.py` after any change to models, settings or documents, then commit the new results.
4. Update packages one at a time and test again.
