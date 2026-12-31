# Notice Guide

[Open Notice Guide](https://coolcode.ca/noticeguide/) — a private, browser-only Canadian ISP copyright-notice reader.

<!-- coolcode:guide -->
Try the fictional notice to see how a genuine provider email could carry a settlement link. Read the two parts separately and check the steps for verifying a message without following its links. Paste text or open a plain-text `.txt` or `.eml` file to review the claimant, work, date and network details in your tab. Treat each match as a prompt to check the original. Missing fields may have escaped detection. No analytics or browser storage. Keep any downloaded review private and use Clear when finished.
<!-- /coolcode:guide -->

## Forwarded settlement links

[Open the guidance without pasting a notice](https://coolcode.ca/noticeguide/#settlement-link). The fictional example pairs a provider warning with a separate demand and an opaque link labelled for settlement. The reader can flag that label even if the URL contains no payment words. It never inspects the destination. An ordinary link alone is insufficient to decide what a page contains. Text pasted from formatted email can omit a target entirely.

Public guidance checked December 30, 2026. [TekSavvy’s cover message](https://www.teksavvy.com/policies/copyright-information/notice-and-notice-wrapper/) and its [public consultation submission](https://ised-isde.canada.ca/site/strategic-policy-sector/en/marketplace-framework-policy/copyright-policy/submissions-consultation-modern-copyright-framework-online-intermediaries/teksavvy) explain the distinction between forwarding and verification. ISED explains why noncompliant notices do not create duties under section 41.26. The [Canadian Centre for Cyber Security](https://www.cyber.gc.ca/en/guidance/spotting-malicious-email-messages-itsap00100) covers independent verification. The [Canadian Anti-Fraud Centre](https://antifraudcentre-centreantifraude.ca/report-signalez-eng.htm) takes suspected fraud reports. This is separate from any copyright dispute.

## Legal references

On **December 31, 2026**, we checked the two sections below and ISED’s guidance. Neither section sets out a process for an ISP to review or correct a notice after forwarding it. The guide suggests a question about the notice and retained records. Individual providers may handle that request differently.

- [Copyright Act s. 41.25](https://laws-lois.justice.gc.ca/eng/acts/C-42/section-41.25.html): required particulars and prohibited settlement/payment/personal-information requests, including references and hyperlinks.
- [Copyright Act s. 41.26](https://laws-lois.justice.gc.ca/eng/acts/C-42/section-41.26.html): forwarding and record retention.
- [ISED: Notices to Canadian Internet subscribers](https://www.ised-isde.canada.ca/site/office-consumer-affairs/en/connected-consumer/notices-canadian-internet-subscribers): a forwarded notice is an allegation, separate from litigation; the notice regime itself does not require a subscriber response.

This is general information, not legal advice. Court papers or other legal correspondence need individual review. The app does not authenticate messages, investigate an IP address, verify ownership, or determine infringement.

## Privacy and limits

The JavaScript parser reads local text only; it performs no fetches. CSP blocks outbound connections, forms, remote scripts and embedded objects. The normal CoolCode metrics script is deliberately omitted in this repository's builder. Source/report links contain only the application ID. Notice URLs appear as non-clickable text. No cookies, localStorage, sessionStorage or service worker. The parser limits input to 250,000 characters. It handles common labels and simple XML text; it does not decode binary/PDF/image inputs, encoded email MIME parts or attachments. Negation detection is conservative, not natural-language understanding. English extraction only; the cited statute also supplies French text.

## Expand or customize

Edit `web/model.mjs`: `FIELD_SPECS` defines field patterns; `decodeNotice()` defines review flags; `REFERENCES` and `REVIEWED` contain source links and the date of actual human review. Add a fixture and test any new wording, including negated/educational examples. Do not advance the review date from a build or automated availability check. No API key or refresh collector is required. Revisit references when law or ISED guidance changes.

## Build and publish

```sh
node --test tests/*.test.mjs
python3 -m unittest discover -s tests -v
python3 scripts/build.py
```

GitHub Actions checks the app in Chromium and publishes `dist/` to GitHub Pages from `main`. PRs only validate. Never commit `dist/`. The hub catalogue record is `tool.json`. No scheduled collector, watchdog freshness target or VPS service is needed.

## Site navigation

The Explore CoolCode bar uses ordinary links to search, the facts library and a related tool. Keep this page independent of site-wide scripts and counters. Nothing from the tool goes into these links. Check the three destinations in `tests/browser_smoke.py` when editing them.
