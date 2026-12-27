# Test the Gold answers with Warwickshire practitioners

Which of three figures could a councillor describe as December spending? Would a supplier
find a market engagement if the search missed item codes? Start with cases 1 and 5.
They take about 20 minutes together. The decisions are realistic scenarios. The records
are public examples. We have no practitioner verdicts yet.

## Use the public exercise

Open the [Warwickshire walkthrough](https://chris-page-gov.github.io/okf-gov-procurement/) without signing in.

1. Decide what you would tell a colleague about the spending figures. Select
   **Reveal Gold answer** to compare your judgement with the proposal.
2. Select **Go to case 5**. Check the search result with and without the item
   codes. You can also [open case 5 directly](https://chris-page-gov.github.io/okf-gov-procurement/#step=5).
3. Select **Give feedback in Microsoft Forms** after either reveal. The same
   form opens in a new tab. Sign in with your WCC account and submit once for
   both cases. Choose a verdict for each, including “I did not try this case”
   if appropriate. Comments are optional. There is no file to send.

The public page collects no answers. Ticks show which proposals you opened
in this tab. They reset on refresh and do not indicate a submission.
The link sends no case data or prefilled answers. The form owner receives
the verdicts and optional comments in WCC Microsoft Forms. The form is set
to omit names and email addresses from responses. Comments can identify
people, so leave out personal details and internal information.
[GitHub Pages records visitor IP addresses for security](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages#data-collection).

Only cases 1 and 5 have a WCC feedback link. Anyone can explore the other
eight examples or use the [printable booklet](https://chris-page-gov.github.io/okf-gov-procurement/participant-booklet.pdf).
Keep feedback out of GitHub. Count skipped cases separately from “Unsure”.
An answer viewed on the site gives no evidence of agreement or completion.

## Run a separate offline session

Use the offline pack for a facilitated review that requires a written first
answer or covers all ten cases. Keep this separate from the WCC form exercise.
Nobody needs to provide the same feedback twice.

1. Give participants the [instructions](participant.txt) and [case sheets](cases.md).
   For the offline version, unzip `WCC-participants.zip` and open `Start here.html`.
   The interactive file contains the answers. Use just the participant PDF to withhold
   them completely. Links open original sources online.
2. Ask each person to write their own answers and cite a field, rule or gap before
   revealing any Gold text. Use Next case to defer a reveal. Distinguish the decision
   they would make, the proposed answer and our interpretation of the evidence.
3. Follow the [session plan](facilitation.txt). Reveal the original question and
   answer, then the [worked example and challenge](facilitator.md). Ask what someone
   could get wrong if they followed the wording. Record a verdict and reason.
4. Collect only the latest saved JSON per participant privately. In the full facilitator
   pack open `Compare reviews.html` and select all those files together. A repeated
   review reference excludes every copy until resolved. A new tab can start a new
   review. References do not establish unique respondents or authenticate results.
   Reviewers can resume a saved review using How to use. The tools send no responses.
   Close the tab and keep exports and printouts in agreed private storage.

| Cases | Suggested reviewers | Decision to test |
| --- | --- | --- |
| 1–3 | Finance, procurement and transparency | Distinguish money paid, estimates, local accounts and reporting rules |
| 4–5 | Procurement, suppliers and public enquiries | Check the notice type and what a search missed |
| 6–7 | Service design, architecture and digital | Check a shared label and the limits of a pattern test |
| 8–10 | Data stewards and information governance | Compare versions and identify the evidence needed for reuse |

For each question record how many people were invited, how many responded and the
counts for Accept, Revise, Reject, Unsure, partial and blank. The tool sees only
files supplied. Reconcile paper returns separately. Keep dissent, suggested corrections
and evidence. Route an unresolved point to the relevant owner. Record their decision,
the revision and a fresh test case before calling an answer validated. Report only
approved, anonymised findings. A review vote cannot establish compliance or grant
rights. The project lead handles the Publications Office enquiry separately.

## How the pack is made

The [ten proposals at a610fe2](https://github.com/chris-page-gov/okf-gov-procurement/blob/a610fe2dd24a15e75720ddbc75924d87906dd331/docs/evaluation/gold-questions.json)
are frozen. The builder checks their digest and pairs each identifier with one case
and one challenge. It preserves the original wording, identifiers and source titles.
The diagrams present three selected observations per case. Case 5 replays a search
on the two published records only. The [source credits](cases.md#credits-and-scope)
cover the payment adaptations and public sector information. No workbook, whole notice
package, private response or newly imported vocabulary is part of the graph.

We used [Google Cloud’s Repo Walkthrough](https://github.com/GoogleCloudPlatform/devrel-demos/tree/686d74c467cdbb25cd57aed103c0d2f61d9f1f6a/agents/repo-walkthrough)
to validate the same case data as four groups, ten nodes, six links and ten steps.
The offline pages, review logic and print layouts are separate project code.
No speech generation or external model service is needed to use the pack.

From the repository root, choose a local output directory outside Git. Python 3.12
can build the offline pages with its standard library. For the optional print, ZIP
and browser checks we used ReportLab 4.5.1, Poppler, Playwright 1.57.0 and Chromium.
Use a suitable local environment for each step. Keep synthetic test screenshots private.

```sh
out="$(mktemp -d)"
python3 scripts/build_workshop.py "$out" --map
python3 scripts/print_workshop.py "$out" --pack
python3 scripts/check_workshop_pack.py "$out"
unzip -q "$out/WCC-practitioner-review.zip" -d "$out/Unzipped review"
python3 scripts/check_workshop_ui.py "$out/Unzipped review/Start here.html" "$out/screenshots"
```

To repeat the Google check, point `GOOGLE` to the linked checkout’s
`agents/repo-walkthrough` directory at revision `686d74c467cdbb25cd57aed103c0d2f61d9f1f6a`.

```sh
node "$GOOGLE/skills/repo-walkthrough/scripts/build_walkthrough.mjs" \
  --data "$out/data.js" --mode website --out-dir "$out/google-check" --no-tts
```

## Maintain the participant site

Only the participant HTML, the question booklet and Git configuration files
belong on the independent `gh-pages` branch. The exercise contains the proposed
answers for local reveal. The PDF withholds them. The graph, facilitator files,
review exports, download folders and screenshots must stay out of the site tree.
The workshop is a research exercise. It does not release the semantic bundle.

With the checked pack above, use a clean, dedicated Pages worktree for `site`.
The builder refuses unexpected files, checks the PDF against the questions and
pins the inline script by hash. It blocks form submissions and connections from
the script. The public reader and the offline workshop share the same evidence
and Gold text but use separate controls. The public build excludes the offline
response script. Only the WCC participant URL belongs on the public page.
Never include an editor, collaboration or results link.

The automated browser test intercepts the Forms click and checks the exact
outbound address and absence of a referrer without submitting a response.
Check the WCC audience and response settings in Forms separately. Follow
the repository’s approval process for a subsequent push. Run the final check
after the Pages deployment completes.

```sh
python3 scripts/build_workshop_site.py "$site" "$out/Participant booklet.pdf"
python3 scripts/check_workshop_site.py "$site" "$out/site-test"
git -C "$site" status --short
python3 scripts/check_workshop_site.py "$site" "$out/live-test" --live
```

On 27 December 2026 the [WCC Forms deployment](https://github.com/chris-page-gov/okf-gov-procurement/actions/runs/52084175865)
at `e2db77b` replaced the public download workflow. Chromium matched the live
HTML and PDF to the reviewed files. It checked the two links, navigation on
desktop and at 375 pixels, and all ten Gold answers. It observed no outbound
requests during the exercise before the Forms click. The intercepted link
sent no referrer. A separate check in WCC Edge followed the live link after
both reveals and confirmed that the participant form showed both verdicts
and the notice about names and email addresses. We submitted no test response.

On 27 December 2026 the [earlier Pages deployment](https://github.com/chris-page-gov/okf-gov-procurement/actions/runs/52075187606)
served the reviewed HTML and PDF from `c1db9b6` over HTTPS. The Chromium check
confirmed the two case decisions survived a local download and restore. It
observed no response requests, cookies or site storage during the review.
A fresh load showed an empty exercise. Wider testing on managed WCC devices
and with assistive technology is still needed.

## Recheck the evidence

Keep the following inputs outside Git. Use the linked source for each file. The
workbook is an Excel Open XML file even though the catalogue describes it as XLS.

- [WCCC-428063900-2203.xlsx](https://api.warwickshire.gov.uk/documents/WCCC-428063900-2203) from the [December 2025 payments page](https://www.warwickshire.gov.uk/directory-record/8916/payments-to-suppliers-december-2025).
- [WCCC-910441259-844.pdf](https://api.warwickshire.gov.uk/documents/WCCC-910441259-844), page 1, entry 1261.1.
- [010168-2025.json](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/010168-2025) and [020920-2025.json](https://www.find-tender.service.gov.uk/api/1.0/ocdsReleasePackages/020920-2025) from Find a Tender.

Run `python3 scripts/check_workshop_evidence.py "$inputs"` with the project dependencies
and Poppler. The check uses workbook and pipeline byte hashes, canonical release hashes
and pinned fork sources. Investigate a change before updating any expected value.
The Booking check uses Python for three specific ASCII patterns. The counterexample
“diary management” is synthetic. No PHP importer ran. The existing
[Gold evaluation](../README.md) remains separate.

The checks reproduce selected observations and the review workflow. They cannot establish
population coverage, legal interpretation, screen reader usability, managed-device
compatibility or the usefulness of an answer to WCC.
