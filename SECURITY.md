# 🛡️ Security

**Author:** KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) · ORCID 0009-0008-5261-043X

## Reporting a problem

Please report a vulnerability privately to [kp26.research.lab@gmail.com](mailto:kp26.research.lab@gmail.com) or
through GitHub's "Report a vulnerability" button. Please do not open a public issue for it.

## What to know

- **API keys** live only in `.env`, which git ignores. No key is ever written to a result, log or report.
- **LLM answers are untrusted data.** Every quote must occur word for word in a passage that was shown to the
  model, cited ids must be among those passages, and report numbers are inserted by code, never by the model.
- **Downloaded texts** are kept byte for byte with their SHA-256 in `regulations/raw/manifest.json`.
- **Fingerprints prove sameness, not truth.** `SHA256SUMS.txt` and `freeze/FREEZE.json` show that files did not
  change; they do not show that the audit is right.
- The tool's output is technical evidence. It is not legal advice and not a compliance certificate.
