# Release plan and fault register

V85 baseline passed --check and 101 Python tests. The supplied logs show application routing and résumé interruptions. Reproduce the following control-flow failures before changing the agent.

- R1. A résumé-only screen with Continue and a generic upload receipt was excluded by locate.
- R2. An autofill button can transition directly to an account gate or populated application without exposing another file picker.
- E1. A job page with unrelated controls and Apply Now can look like a final application form.
- S1. The final review may omit the title after changing steps. Require a stable job identifier or title plus applicant evidence. Keep the single-attempt SQLite guard.
- P1. Separate local applicant data from source and verify migration without changing the application ledger.

## First repository release

- R1 and R2. Updated locate and upload. Recognise résumé-only screens with a receipt and a unique Continue action. Prefer a visible modal over background forms. Rescan after an account gate or populated form appears and allow up to 30 seconds for an upload acknowledgement.
- E1. Treat a listing with an Apply button and optional location/search filters as an employer opener. Keep submission behind deliver.
- S1. A verified origin and exact requisition identifier can support a review that omits the title. The applicant, required fields, destination, explicit submission flag, database reservation and receipt checks remain in place. Wait up to 30 seconds for the receipt.
- P1. Moved private data to a local importer. Split the browser scripts into separate files. Replaced private fixtures with synthetic examples, including a generated PDF. Added regression tests and an intercepted full employer flow through a receipt.

The initial workflow checks reproduced three behavioural failures and one missing job identity helper. The offline suite passed 108 Python tests, the built-in checks and 49 JavaScript cases. Both Chrome suites were blocked at launch by a missing Chromium executable in the build environment. Run install.sh on Ubuntu. No live submission or employer integration was tested here. A site that hides its actions, changes identifiers or supplies no upload receipt can still need review.

## Résumé handoff investigation

- R3. Reproduce a disappearing file widget after Submit Resume. Require a stable new personal information form, preserve upload failure checks and prevent duplicate transfers.
- R4. Exercise same-tab navigation during polling, changed requisitions and pre-existing forms. Keep identity, destination and final receipt checks.
- L1. Distinguish LinkedIn navigation, form arrival and confirmed submission in progress messages. Run static, unit and intercepted browser suites.

### Changes and verification

- R3 and R4. The upload loop waited for attachment evidence even after the portal removed the entire upload step. The scanner in browser/upload_and_cookies.js recognises a personal information screen with visible labelled inputs. agent.py upload now rescans after three consecutive observations of a new screen without upload controls or busy indicators. It retries a destroyed navigation context within the polling budget and stops for conflicting job IDs or upload errors. This transition does not verify server storage of the PDF.
- L1. click_destination and external76 log the LinkedIn click and employer form separately. Only the final employer receipt can produce submitted.
- R5. A parsed row conflict stopped unrelated fields. external76 and reconcile allow independent known required answers while preserving the review stop before navigation or delivery. Identity conflicts still stop immediately.
- Reproduced the missing transition, interrupted scan, redirect handling and row conflict before fixing them. Added tests in test_workflow.py, test_scanner.js and test_browser_portal.py. Reviewed duplicate upload protection, mismatched jobs, pre-existing forms, rejection, independent field writes and final submission guards.
- 116 Python tests and 52 JavaScript cases passed. Python compilation, global names, Playwright signatures, shell syntax and agent.py --check passed. Both browser commands failed at launch due to the missing Chromium executable. The new intercepted browser test remains unverified. Run bash install.sh on Ubuntu. No live employer or Ollama test was performed.

## Workday follow-up plan

- W1. Reproduce country and phone type conflicts. Use the profile only for uniquely identified required dropdowns and rescan after each edit. Preserve other prefill checks.
- W2. Reproduce a prior registration claim leaving the account loop idle. Try a verified sign-in once, keep verification manual and retain the 300-second bound.
- W3. Check duplicate attempts, changed destinations, stale controls, browser availability and existing tests before publishing.

### Workday results

- W1. check_saved rejected mismatches before reconcile. correct_default and setfield now correct a unique required contact dropdown once, using profile values and a fresh snapshot. browser/form_snapshot.js reads the visible button label before a coded button value. Other prefill conflicts still block delivery.
- W2. wait84 previously suppressed further registration after a stored claim and lacked a login path. registered_before and workday_login use that claim to route to sign-in on a verified tenant. Limit requests per process. Reject changed destinations, ambiguous controls, different emails and verification challenges.
- W3. external76 and await_edit rescan after a correction within a five-minute budget. follow handles a sole redirected popup without an opener when the job and employer match. These changes address possible routes to review. The exact live defaults and the cause of the employer landing-page stall remain unknown.
- Added test_wait.py and test_browser_portal.py cases. Reproduced the idle registration path and missing recovery functions before implementation. Reviewed duplicate registration, cross-origin actions, inconsistent identity, delayed edits, timeouts and wrong popup targets. The two-dropdown test reaches a mocked delivery boundary.
- 126 Python tests, 52 JavaScript cases, built-in checks, compilation and shell syntax passed. Chromium is missing at /usr/lib/chromium/chromium. Both browser suites failed at launch and live integrations remain untested. Run bash install.sh on Ubuntu.

## W4. Workday still reports verification after sign-in

- Reproduce the existing browser failure offline with an unchanged /login URL. Check phase84 and the shared challenge gate used by the application loop, uploads and delivery.
- Require a visible application step and no active sign-in, loading or verification indicators. Preserve unrelated login gates. Run the full offline suite and attempt both browser suites.

### W4 results

The offline reproduction returned verify and exhausted the simulated wait. agent.py now shares the verification text check across phase84 and workday_step_visible. challenge permits a stale /login route on a tenant Workday host only with a visible application step and no active login or verification signals. test_wait.py adds three regression tests covering the transition, resumption and negative cases. Review added text-only passcode and human verification checks. The original browser test is unchanged.

129 Python tests and 52 JavaScript cases passed, along with compilation, static checks, shell syntax and agent.py --check. Both browser commands failed at launch because /usr/lib/chromium/chromium is absent. Run the original test and full installer on Ubuntu. No live sign-in or application was attempted.

## Startup plan and fault register

- C1. Playwright resolved Chrome's profile endpoint but failed to connect. Reproduce a transient disconnect and repeated failure. Keep the existing profile, limit retries and omit connection identifiers from errors.
- I1. The installer reruns slow browser fixtures on every update. Run short offline checks on first setup, remember success and retain all tests through an explicit full run. Test repeat installs and failure recovery.

### Startup results

- C1. agent.py run now uses connect_chrome. It retries Chrome profile discovery once after five seconds, with a 30-second timeout per attempt, and reports actionable guidance without printing the WebSocket URL. This runs before the job queue. The trace alone does not identify why the connection failed.
- I1. install.sh records successful setup locally. Offline checks run on the first install with this version. Browser suites and repeat checks are available via bash install.sh --full-test. run.sh already starts without installation or regression tests.
- test_routes.py reproduces the repeated check and covers setup failure, subsequent success, manual full tests, invalid arguments and mocked connection recovery. Reviewed retry limits, profile selection, error output and marker placement.
- 132 Python tests and 52 JavaScript cases passed. Compilation, static checks, shell syntax and built-in checks passed. The connection-only command exercised the unavailable-browser retry and clean exit. Both browser suites were blocked by missing Chromium here. A successful connection to the user's Chrome remains untested.

## W5. Registration and manual handoff

- Reproduce a legacy create attempt forcing login on an explicit registration form. Use the actual screen, respect existing-account responses and reserve a bounded recovery attempt.
- Reproduce an unrelated busy indicator or account link hiding an actionable application. Retain verification gates and the original deadline. Check sign-in panels without native forms.

### W5 results

- agent.py account_action and wait84 distinguish registration forms from sign-in and pending requests. reserve_registration records a single new reservation scoped to site and applicant. It allows one recovery from old pre-click records. Existing-account notices select login. workday_login recognises a bounded panel without a native form.
- phase84 and workday_step_visible use browser/workday_form.js to identify actionable application controls outside busy regions. wait84 and upload allow one further Autofill entry after an account gate if no file was sent. Native file inputs take priority on return.
- test_wait.py, test_scanner.js and test_browser_portal.py cover stale claims, duplicate attempts, manual return, busy controls, verification and post-account upload state. Review caught the shared login URL gate and an exhausted Autofill marker. 140 Python tests and 56 JavaScript cases passed, along with syntax, static and built-in checks. Both browser suites were blocked at launch by missing Chromium. The live Citi DOM, account status and sign-in remain unverified. Recovery assumes the application continues in the same tab. An unconfirmed new registration request is not repeated automatically.
