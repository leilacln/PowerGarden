# Host Power Garden on Streamlit Community Cloud

This edition adds a Streamlit entrypoint while retaining the pixel game interface
and the Python thermodynamic model. There is no external backend to deploy.

## Put these files in your GitHub repository

Repository: https://github.com/leilacln/PowerGarden

Extract this ZIP and copy the CONTENTS of its Power_Garden folder into the root
of your existing repository, then commit and push normally. Your repository
root should contain:

- app.py
- cloud_api.py
- cloud_frontend/index.html
- cloud_frontend/assets/ (keep the whole directory)
- model.py
- missions.py
- requirements.txt
- .streamlit/config.toml

The ZIP includes the full project, so copying its entire contents is easiest.
The root index.html and launch.py still support the original desktop launcher.
You do not need to commit a virtual environment, node_modules, or generated caches.

## Test the Streamlit entrypoint locally

Use Python 3.12 for the closest match to the recommended Cloud setting.
From your repository root:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

On Windows, use `py -3 -m pip ...` and `py -3 -m streamlit ...` if your Python
command is `py`. Keep the terminal open. Test the opening tutorial, one failed
and one successful mission, and the parameter study in the browser it opens.

Do not deploy launch.py as the Streamlit entrypoint. It is the separate desktop
HTTP launcher. The hosted entrypoint is app.py.

## Deploy

1. Open https://share.streamlit.io and sign in to your Streamlit account with
   access to the GitHub repository.
2. Click Create app, then choose the option for an existing GitHub app.
3. Enter these exact fields:

   | Field | Value |
   | --- | --- |
   | Repository | leilacln/PowerGarden |
   | Branch | main, or the actual branch you pushed |
   | Main file path | app.py |
   | Python version (Advanced settings) | 3.12 |
   | App URL | Choose an available subdomain |

4. Click Deploy. Check the build logs if installation reports an error.
5. Once the game opens, test a mission and the parameter study at the hosted URL.

If you deliberately keep the project inside a subfolder, use that actual path
instead, such as Power_Garden/app.py. The instructions above assume root-level
files so your main file path is simply app.py.

## Make it private for your instructor

An app URL alone does not make an app private. The default visibility follows
repository visibility. Open the app's Settings or Share settings, restrict access
to specific people, and add your instructor's email as a viewer. Streamlit sends
that viewer an invitation. The instructor may need to sign in before opening the
private app. Include the deployed Streamlit URL in your submission.

Community Cloud currently permits one private app at a time. If the private-app
limit is already in use, resolve that in your Streamlit account before creating
another private deployment. This package does not change repository or app access.

## Updating the game later

If you change index.html or assets/, rebuild the hosted copy before committing:

```bash
python prepare_cloud.py
```

Commit both your changes and the updated cloud_frontend directory. Changes to
model.py or missions.py are read by the cloud app directly. Streamlit redeploys
from the connected repository when it detects a new commit.

## Dependencies and data

Only Streamlit is needed to host and play the game. requirements.txt lists it.
The original plotting/report dependencies are in requirements-analysis.txt and
are optional. No API keys, secrets, database, Node build, or paid hosting service
is required for this version.

Flowers and comparison runs save in each browser, not in a shared server file.
Moving from localhost to a hosted URL gives the browser a different save location.
Export a garden backup locally and restore it in the hosted game if you want to
carry your existing progress over.

## What was checked here

- 24 Python model, mission, server, and cloud-packet tests passed.
- The actual hosted HTML and JavaScript passed a simulated Streamlit host check
  against real Python calculations, including all six failing starts and passing
  designs, sequential unlocks, invalid/stopped/stale rejection, backup restore,
  and a 60-point parameter study sent in one batch.
- The original thermodynamic model is unchanged.

A real Streamlit installation and authenticated Community Cloud deployment could
not be run in this build environment. The local Streamlit browser test above and
one hosted test are the remaining deployment checks. No live app URL has been
created yet.

## Troubleshooting

- **File does not exist:** app.py must be in the branch and path selected in Cloud.
- **ModuleNotFoundError: streamlit:** install the included requirements.txt.
- **Blank component or missing font:** commit cloud_frontend/index.html AND its
  assets directory. Run prepare_cloud.py if needed.
- **Game waits for a calculation:** open the Streamlit logs, reload once, and verify
  model.py and missions.py sit beside app.py.
- **Old saves are missing:** saves belong to each browser and origin. Restore a
  previously exported garden backup in the new hosted URL.
- **Instructor cannot open the app:** verify app privacy settings and the exact
  viewer email, then ask them to use the invited account.

Official documentation checked December 16, 2026:
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/app-dependencies
https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app
https://docs.streamlit.io/develop/concepts/custom-components/components-v1/intro
