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
