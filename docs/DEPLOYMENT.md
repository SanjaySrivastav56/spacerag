# Publishing, backup and care

## What is online

| Where | What it is | How it updates |
|---|---|---|
| [Vercel](https://spacerag-project.vercel.app) | The website with saved answers | Not automatic yet |
| [GitHub Pages](https://sanjaysrivastav56.github.io/spacerag/) | A backup copy of the same website | On every push to `main` |

The full app, with the AI model, is not online. It runs on your own computer.

## Change the website

The website is the file `docs/index.html`. It is made by a script, so change the script or the data and not the file itself.

```powershell
& "$env:USERPROFILE\.venvs\spacerag\Scripts\python.exe" scripts\make_site.py
```

Then commit your changes and push them to GitHub. GitHub Pages updates by itself after a few minutes.

## Vercel

The settings are in `vercel.json`. They tell Vercel to publish only the `docs` folder, without installing or building anything. There are no passwords or environment variables.

The Vercel project is not connected to GitHub yet, so a push does not change the Vercel website. To connect it:

1. Open the project on Vercel.
2. Go to **Settings**, then **Git**.
3. Choose **GitHub** and confirm the code that Vercel emails you.
4. Pick the `spacerag` repository and press **Connect**.

After that, each push to `main` should update the Vercel website.

## A full demo online (not set up)

The app has a demo mode that could run on Streamlit Community Cloud. It searches the documents and shows saved answers, without the AI model and without uploads. It has never been tried on Streamlit, so it may not work there.

To try it:

1. Sign in at [share.streamlit.io](https://share.streamlit.io) with GitHub.
2. Create an app from the `spacerag` repository, branch `main`, file `app.py`, Python 3.13.
3. In the **Secrets** box, add `SPACERAG_DEMO = "1"`.
4. Wait while it downloads the documents, then test the link before sharing it.

## Free plan limits

| Service | Main limits | Official page |
|---|---|---|
| Vercel Hobby | Personal and non-commercial use only. 100 GB of traffic a month. Vercel can remove free projects. | [Plan details](https://vercel.com/docs/plans/hobby) and [terms](https://vercel.com/legal/terms) |
| GitHub Pages | Site up to 1 GB, about 100 GB of traffic a month, not for running an online business. | [Limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) |
| Streamlit Community Cloud | Sleeps after 12 hours without visitors. Saved files may be lost. | [App management](https://docs.streamlit.io/deploy/streamlit-community-cloud/manage-your-app) |

Free services can change their rules or close, so no link is guaranteed forever. Keeping two copies of the website helps.

## Backup

- The code and website are stored on GitHub.
- PDFs you uploaded yourself are not. Copy the folders `data\uploads` and `data\index` to a safe place.

## If something breaks

**The search index is damaged or missing.** Delete the folder `data\index`, then run the command below. Add your own PDFs again in the app.

```powershell
& "$env:USERPROFILE\.venvs\spacerag\Scripts\python.exe" scripts\build_index.py
```

**A document link stops working.** Put the new link in `data\catalog.json`, run `scripts\download_documents.py`, then build the index again.

## Every few months

1. Open both website links and check that they load.
2. Run the tests with the command below.
3. If you changed the model, settings or documents, run `scripts\run_benchmark.py` and commit the new results.
4. Update one package at a time and test again.

```powershell
& "$env:USERPROFILE\.venvs\spacerag\Scripts\python.exe" -m pytest tests
```

## Rights to the documents

GitHub holds links to the documents and a script that downloads them, not the PDF files. The NASA records used here are marked for public use. ISRO's reuse rules have not been checked, so check them before adding ISRO files or long extracts to the repository.

The saved test results contain short answers taken from the documents.
