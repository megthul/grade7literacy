# Lakeshore Grade 7 Literacy Support: Google Classroom setup

This version runs as a Google Apps Script web app on your school Google account. You post **one link** in Google Classroom:

- **You** (the account that deploys it) open the link and get the full teacher dashboard: class tracker, evidence, groups, oral reading checks, overrides, groups, assignments and printable progress summaries.
- **Students** open the same link and see only their own lessons, their diagnostic, and a "My scores" table. The server never sends one student's data to another student, and it rejects any attempt by a student to change scores, overrides, oral checks or another student's work.

All data is saved in a private Google Sheet in your Drive. Students can't open it.

> **Before using with real students:** check with your school or CBE technology/privacy contact. Apps Script web apps that store student work may need approval (FOIP, district Apps Script and data-storage policies). Google Workspace for Education data may be stored outside Canada.

## 1. Create the script (about 10 minutes, once)

1. While signed in to your **school** Google account, go to <https://script.google.com> and click **New project**. Rename it (for example "Grade7literacy").
2. In the file list on the left, click `Code.gs`. Delete everything in it, then paste in the full contents of [`Code.gs`](Code.gs) from this folder.
3. Click **+** next to Files, choose **HTML**, and name it exactly `Index` (Google adds `.html`). Delete what's in it, then paste in the full contents of [`Index.html`](Index.html).
   - On GitHub, open the file, click **Raw**, then select all and copy.
4. Optional: in **Project Settings** (gear icon), tick **Show "appsscript.json" manifest file in editor**. Open it and replace its contents with [`appsscript.json`](appsscript.json). This sets the time zone to Edmonton.
5. Click **Save** (disk icon).

## 2. Run setup once

1. In the toolbar's function menu, pick **setup**, then click **Run**.
2. Google asks for permission. Click **Review permissions**, choose your account, then **Allow**. The script needs this to create and update its Sheet.
3. Open **Execution log**. It prints the link to a new Sheet called "Lakeshore Grade 7 Literacy data (private: student progress)" in your Drive. Don't share that Sheet with students.

## 3. Deploy the web app

1. Click **Deploy → New deployment**. Click the gear next to "Select type" and choose **Web app**.
2. Set:
   - **Execute as:** Me
   - **Who has access:** *Anyone within [your school district]*. If students' accounts are on a different domain than yours, choose *Anyone with Google account* instead. Students still must sign in, and they only ever see their own work.
3. Click **Deploy** and copy the **Web app URL** (ends in `/exec`).

## 4. Post it in Google Classroom

1. Open the URL yourself first. You should see the teacher dashboard with "No students yet".
2. In Classroom, go to **Classwork → Create → Material** (or Assignment), choose **Add → Link**, and paste the `/exec` URL.
3. When each student opens it for the first time they're added to your tracker automatically. Their name shows as the first part of their email (for example `jsmith`). You can rename them in **Student view → Rename** if you like.
4. Click **Refresh student work** on the tracker to load the newest results while students are working.

Students start with the untimed "Find my starting point" diagnostic. Their progress saves after every answer, so they can close the tab and pick up where they left off on any device.

## Co-teachers

To give another teacher the dashboard: in the script, open **Project Settings → Script properties → Add script property**. Set the property name to `TEACHER_EMAILS` and the value to their email (separate several with commas). They use the same link.

## Updating to a new version

After pasting new `Code.gs` or `Index.html`: **Deploy → Manage deployments**, click the pencil on your deployment, set **Version** to **New version**, then **Deploy**. The link stays the same, and student data in the Sheet is kept.

## Trying it as a student yourself

On the dashboard, **Try as student** opens a "Test student" so you can play lessons without using a real student's record. To see exactly what a student sees, open the link in a browser signed in as a test student account.

## Troubleshooting

| You see | Fix |
|---|---|
| "Please sign in" | The person isn't signed in to Google, or is using a personal account the deployment's access setting doesn't allow. |
| "You need access" / Google error page | Check **Who has access** in the deployment (step 3). |
| A student's name is missing from the tracker | They haven't opened the link yet, or click **Refresh student work**. |
| "Not saved yet. Retrying…" | The connection dropped. It keeps retrying; don't close the tab until it says "All work saved". |

## For whoever maintains the code

`Index.html` is generated from the main app (`../index.html`) by `build.py`. After changing the main app, run `python3 classroom/build.py` and paste the new `Index.html` into the script.
