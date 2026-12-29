# Apply Agent

Python and Playwright automation for the existing Ubuntu browser-agent installation. It searches LinkedIn and opens external employer portals. LinkedIn Easy Apply stays excluded.

## Upgrade from V85

Stop any running copy. Keep the existing browser-agent folder, signed-in Chrome session and Windows Ollama setup. Clone into a separate folder.

```bash
cd ~
git clone https://github.com/ethanw0908/apply-agent.git
cd ~/apply-agent
bash install.sh
```

The installer uses the Python environment in `~/browser-agent/.venv`. On first setup it runs offline checks before importing the profile from an unmodified V85 script. A successful setup writes recruit-state/.setup-checked. Later installs skip tests. Run bash install.sh --full-test to repeat all checks including the intercepted browser fixtures. It makes no live applications. It needs the existing Playwright installation, pypdf, and Chrome or Chromium. Node.js runs the additional scanner checks. The old version and job database remain in place.

## Run

```bash
cd ~/apply-agent
bash run.sh
```

Draft mode can accept cookies, upload a résumé and fill external forms. For real submissions use the following command.

```bash
cd ~/apply-agent
bash run.sh --submit
```

Review the options in run.sh before using it. The live preset searches ten pages of New York investment banking summer internships without a count cap. It retries matching review entries, allows supported Workday registrations and accepts narrowly matched required terms. The password is stored through Ubuntu Secret Service when available. Use a dedicated password. Some logins, verification codes, CAPTCHAs and ambiguous fields require manual attention. Keep the original application tab open.

Only a confirmed employer receipt marks a job submitted. An uncertain click stays blocked from automatic retry. Check the portal before taking further action on a submission_unconfirmed entry. Avoid running two copies.

## Updates

```bash
cd ~/apply-agent && git pull --ff-only
```

The live data directory defaults to `~/browser-agent`. Override it with an absolute APPLY_AGENT_HOME path. Keep it outside this repository. The importer preserves an existing profiles/application.local.json. The résumé stays in documents/resume.pdf. History and logs stay under recruit-state, including history.db and applications.jsonl. Never commit personal files. sample.json is for isolated tests only. This upgrade does not provision a fresh Chrome or Ollama installation.

## Connecting to existing Chrome

After setup, use bash run.sh for drafts or bash run.sh --submit for live applications. Neither runs the installer. Keep the signed-in Ubuntu Chrome window open. Open chrome://inspect/#remote-debugging in that window, enable remote debugging and approve the agent connection if prompted. The agent uses the same Chrome profile on both attempts. It waits five seconds before retrying once. It never starts a replacement profile.

To check only the connection without starting applications, run this from the repository.

```bash
~/browser-agent/.venv/bin/python agent.py --connect-test
```

## Code and checks

- agent.py retains the original entry points and browser orchestration.
- workflow.py contains listing, upload and review decisions. browser/ contains the JavaScript that reads page controls.
- local_profile.py imports the local V85 profile and scoped answers. The importer checks the original script digest before loading it in temporary test mode.
- install.sh lists the commands for individual checks. The intercepted browser tests use synthetic records and an isolated database. They cannot establish that live employers will accept submissions.

See CHANGELOG.md for known limits and test results.

## Workday recovery

The live preset checks the visible Workday screen before choosing Create Account or Sign In. An old registration attempt alone does not prove account creation. A registration screen can receive one fresh attempt per verified site and applicant after upgrading. An existing-account message routes to sign-in. After manual completion, keep the original application tab open. The agent rescans it and can reopen Autofill once if the earlier click opened the account screen without sending a PDF. The agent makes at most one sign-in request per site and applicant per process. A registration attempt does not establish that an account exists. Complete email verification, CAPTCHA or an unsupported login in the original application tab. Never paste a password into a log or commit it.

The agent can replace a different required country or phone type dropdown selection with a unique match for the local profile. For unresolved form fields, edit the current tab and let the agent rescan. The correction window lasts up to five minutes from the first unresolved form issue per application. Account waiting has a separate five-minute budget. A timeout records review_needed. Only submitted means the agent saw a final receipt. Keep history.db intact to prevent duplicate submissions.

## Local batch options

Run a single draft first with `APPLY_LIMIT=1 bash run.sh`. The existing signed-in Chrome and local profile are still required. The runner checks the Desktop for a PDF named after the profile's first and last names followed by “Finance Resume”. It ignores spacing, punctuation, accents and case. If none matches, it uses the existing documents/resume.pdf. For multiple matches or a different desktop location, export APPLY_RESUME with the full PDF path. Confirm the printed path and compare the private profile's work history with this PDF. Changing the PDF does not rewrite employment records.

Set optional variables in the terminal before starting a batch. Keep private values outside the checkout.

- APPLY_LANGUAGES accepts comma-separated overrides such as `Spanish=Intermediate,Italian=Fluent`. This sets reading, writing, speaking, listening and overall together. It preserves native status and unspecified languages. For different skill levels per ability, edit LANG in the private profile instead.
- APPLY_US_AUTHORIZED=yes enables the direct US authorisation answer only if accurate. Sponsorship is a separate question.
- APPLY_START, APPLY_PAGES and APPLY_LIMIT default to 1, 10 and 0. Zero means all eligible external openings across the selected pages. APPLY_KEYWORDS and APPLY_LOCATION override the search text. The internship filter still applies. The runner scans the available cards and advances using LinkedIn offsets, without assuming exactly 24 matches.
- The launcher uses flock to prevent concurrent batches in the same data directory.

On supported forms the runner can add explicitly labelled work and language rows and remove extra blank rows. Check imported values and ambiguous controls manually. A previous unconfirmed account request on the Create Account screen pauses for manual completion to avoid duplicate registration. Leave the original tab open. Review signature requests and advance manually. Status and unresolved steps appear in the private applications.jsonl log.
