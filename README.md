# Lakeshore Grade 7 Literacy Support

A browser-based Grade 7 word-study intervention prototype: later-stage UFLI skills (Lessons 89+) taught alongside morphology, with an untimed diagnostic, adaptive pacing, and a teacher tracker that keeps decoding, spelling and morphology evidence separate.

## Two versions

- **Demo (`index.html`):** open it in any modern browser. No install, accounts or server needed (fonts load from Google Fonts when online). Uses fictional sample students and saves only in that browser.
- **Google Classroom (`classroom/`):** a Google Apps Script web app. You post one link in Classroom; your account sees the full teacher dashboard and each student sees only their own lessons and scores. Data is stored in a private Google Sheet in your Drive. See [classroom/SETUP.md](classroom/SETUP.md).

## What's inside

- **Student view:** untimed, resumable "Find my starting point" diagnostic, then 10–15 minute sessions: review item, worked example (syllables vs. morphemes), guided practice with hints, fresh independent check, and a short transfer text.
- **Six playable lessons:** oo/ew/ue/ui with -ed (UFLI 89–91), ea as /ĕ/ (94), oi/oy/ou/ow (95–96), prefixes and suffixes (101–105), suffix spelling changes (109–110), and Latin roots rupt/dict/port (beyond UFLI).
- **Teacher view:** class-by-skill grid, the reason and evidence for each student's next activity, suggested groups, oral reading checks, overrides, progress summary, CSV export, scope map, Alberta Grade 7 ELA alignment, and editable proficiency rules.

All lesson content is original. Skill references are labelled "aligned to a skill in UFLI Lesson X"; this project is not affiliated with UFLI or Word Connections.

## Data and privacy

**Demo:** progress is saved in the browser's localStorage only. Anyone using the same browser profile can see every record, and clearing browser data erases it. The bundled sample data uses fictional student IDs. Do not enter real student names. A school rollout would need district-approved sign-in, teacher-only access, a privacy impact assessment under Alberta's FOIP Act, and Canadian server storage with retention rules.

**Classroom version:** students sign in with their school Google account. The server returns only a student's own records and rejects student changes to scores, overrides, oral checks or other students' work. Get school/district approval before using it with real students; see the note in [classroom/SETUP.md](classroom/SETUP.md).

## Still to verify

- UFLI lesson numbers 111–118 had conflicting public listings; confirm against the UFLI Foundations Toolbox.
- Alberta Grade 7 ELA outcome wording for 4.2 and "Use references" should be checked on LearnAlberta.
