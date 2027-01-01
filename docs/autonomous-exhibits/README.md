# How Project ATLAS chooses an exhibit

**Operating reference · December 28, 2026**

Start with [the astronomy decision and original email](runs/2026-12-27-sky-search.md). Compare it with the [reusable email template](report-template.txt) and the [ATLAS instructions for the scheduled task](procedure.txt). Browse [all decisions](runs/) to see which ideas were deferred and why.

The **Weekly Master Project Review** runs Fridays at 3 pm Indianapolis time. Its independent science search can publish at most one addition per scan. The founder can also request a search directly. The December 27 example was such a request. This procedure covers independent ATLAS searches. The IAS stewardship trial and outreach campaign have separate instructions.

## Teach mathematics and programming in both directions

**Observe → Describe → Calculate → Represent mathematically → Program → Verify.**

Apply this to every new or substantially revised Project ATLAS exhibit, including extensions, scheduled work and founder requests. Keep Capture → Analyze → Publish as the inquiry cycle. Use these teaching steps within it.

1. Invite a prediction and a concrete observation. Describe what changes and what stays fixed in everyday language.
2. Work a numerical example before generalizing. Show intermediate arithmetic, units, conversions, signs and assumptions. Explain why each operation is needed.
3. Introduce symbols one at a time. Pair the relationship with short code or readable pseudocode. Match names, units, operators and old versus new values. Use the exhibit’s language. No prior coding experience should be required.
4. Have learners cover the code and reconstruct it from the mathematics, then cover the mathematics and reconstruct it from the code. Include a worked answer and a hand trace. For a qualitative activity use a meaningful comparison, count or decision rule and its conditional logic.
5. Predict and test a changed input, including a boundary case when useful. Record expected and observed results. Distinguish checking a translation from checking a model against independent measurements. Explain discrepancies and limits.

Before publishing, identify where both translations occur and record the worked example and changed-input check in the review or release notes. Repair missing steps before release. A pair of unexplained listings is insufficient.

[Handbook §2](https://randosy.github.io/project-atlas/atlas/handbook/#s2) · [Worked tank example](https://randosy.github.io/project-atlas/atlas/change-rate-accumulation/#notation)

## Decisions adopted on December 27

| Decision | Why it matters |
| --- | --- |
| Survey current science and mathematics, especially work enabled by AI. Identify who supplied each idea. | A founder-proposed rocket activity illustrates the method. It cannot count as the system’s independent discovery. |
| Choose a question students can test. Allow a scan to end without an exhibit. | An interesting headline alone supplies little evidence that an investigation will work. |
| Give every new investigation a searchable exhibit entry, even when it extends another lab. | A learner looking in the gallery should find the investigation without knowing its parent page. |
| Send a separate plain-text report during every scan. | The founder can review decisions even when publication is blocked or no lead qualifies. |
| Keep “Other leads considered” in every report. | The alternatives reveal what else was happening in science and what made this choice preferable. |
| Preserve the evidence on GitHub. | A successor should be able to trace a decision from source to test to publication without mailbox access. |

## From a news story to a classroom test

1. Check the original research and identify exactly what AI did. Link the sources. Separate observations, simulation and speculation.
2. Look for a missing connection to an existing investigation or mathematical tool. For each serious candidate, describe a possible learner test and the evidence needed. Prefer a small reproducible extension when it fits.
3. Begin with a learner prediction. Let the experiment reveal why mathematics is useful. Provide teacher and learner guidance, credit contributions and link both ways. Use original or authorized material.
4. Independently check calculations and exercise the browser controls. Record expected and observed results, sample sizes, failure cases and limitations. Preserve reproducible inputs or test code when available.
5. Feature the new activity in its subject gallery in the [Exhibits directory](https://randosy.github.io/project-atlas/atlas/exhibits/). Update gallery and overall counts. Add relevant topic links, including [Probability and Uncertainty](https://randosy.github.io/project-atlas/atlas/uncertainty/) when appropriate. Revise an existing entry in place.
6. Update the handbook and its illustrated PDF in the same release. Follow the checks below.
7. Commit scoped changes on `RandoSY/project-atlas` branch `atlas-web-preview`. Preserve concurrent work. Check the deployment, direct page, gallery search by title, topic links and return links. Reserve “published” for verified live results.

## Keep the homepage clear

For every autonomous exhibit include date (YYYY-MM-DD, Indianapolis publication day), summary and image (existing path relative to web/atlas/) in its handbook.json row. Pages generates What’s New, the gold count index and RSS from that register. For a substantive revision retain history and add a dated entry to web/atlas/whats-new/history.json. Verify the direct link in the live archive and feed before reporting publication.

Preserve the ATLAS homepage. Feature new work in Exhibits, its subject gallery and topic indexes. No homepage promotions, layout or shared style edits. Only sync handbook versions, downloads and edition archive there. Run python3 tools/check_atlas_home.py before publication. Fix violations without weakening the check. Follow docs/autonomous-exhibits/README.md.

The [approved design](https://github.com/RandoSY/project-atlas/commit/43ef16de2ec5117237ca3f7e0b08333cc27bea39) applies to scheduled and on-demand autonomous additions, including extensions. Keep the compact masthead, teal and gold introduction, inquiry message, Capture → Analyze → Publish, five illustrated galleries, tabs, topic strip and four existing features. Preserve the top-of-page opening behavior and direct section links. Keep exhibit styles local. Put announcements in the existing report. Leave the homepage and shared assets alone except for handbook maintenance. Reserve changes to the design and featured selections for a separate editorial request.

Review the homepage diff and check the gallery path to the new work. The Pages handbook check also runs the homepage structure test. It checks the source before generated site navigation, allows edition history to grow and excludes About and Future content from link counts. It cannot assess visual appearance. For intentional design changes, review desktop and phone layouts and update the check alongside the design if needed.

## Handbook release rule adopted December 28, 2026

Every autonomous exhibit belongs in the Successor’s Curriculum Handbook, including a new investigation in an existing lab. Apply this rule to scheduled and directly requested independent searches. Before selecting another addition, review the latest decision records for incomplete releases and finish those first. A scan with no addition requires no edition change.

1. Read the [current handbook](https://randosy.github.io/project-atlas/atlas/handbook/). Advance its version and retain previous editions. Update the live index, versioned source, contents, pagination and download links across ATLAS. Keep the Pages build and version-specific audits in sync.
2. Write a teaching entry with the exhibit title, learner prediction, experiment, mathematical connection, teacher guidance and a labeled figure with a caption. Link to the activity and back to the handbook. Explain AI’s contribution where relevant.
3. Append a row to [the register](handbook.json). Use the directory article ID for `gallery`, the handbook section ID for `section`, the shared title and the exhibit link relative to the handbook. Retain existing rows. For revisions, keep the existing entry current.
4. Regenerate the illustrated PDF. Run `python3 tools/check_autonomous_handbook.py _site` on the built site with PyMuPDF installed. Pages checks each registered title and destination in the directory, web chapter and PDF, plus an anchor link and graphics. Keep the title, graphic and clickable link together on a PDF page. Compare new directory entries against the register yourself. The checker cannot identify an omitted registration.
5. Open both live editions. Follow the contents and exhibit links. Inspect the rendered pages for legibility, clipping and correct captions and page numbers. Record the edition, section, pages, both direct URLs and checks in the report and decision record. If either edition is missing or stale, report a partial or blocked release and name the repair needed. Send the usual report even when blocked.

## How to check the report

Use the [plain-text template](report-template.txt). Preserve the greeting, heading order, short bullets and standalone URLs. Use the actual local date and outcome. For a blocked or empty search, replace the publication claim in both subject and opening, retain all headings and explain what was checked and what remains unresolved.

Under **Other leads considered**, aim for at least two distinct credible alternatives when available. For each, explain what drew attention, what a learner could test, why it was deferred and what evidence could revive it. Include a source link. Mention a broader pattern only when supported. If the search was narrow, say so. Finish with a proposed next question.

Send one report to the configured founder address for the scan and its exhibit. Check Sent first. Record Gmail acceptance privately. Acceptance does not establish inbox delivery. If uncertain, retain the report privately, flag the gap and check Sent again before retrying at the next run.

## Review and recovery

For each scan, add one dated record under `runs/YYYY-MM-DD-topic.md`. Use the following checklist, including for a deferred or blocked decision where applicable.

- [ ] Date, outcome, question, founder direction and independent contributions
- [ ] Sources, alternatives, selection rationale and reasons to reconsider
- [ ] Changed paths, original supporting materials, test procedure, results and limits
- [ ] Exhibit commit, deployment run, live gallery entry and related links, or precise blocker
- [ ] For new exhibits, handbook edition, section, PDF pages, both live URLs and verification results or outstanding repairs
- [ ] Next question clearly marked as proposed

Verify the record on GitHub. Keep contact details, message identifiers, private correspondence and unrelated review material private. Link third-party sources. If GitHub is unavailable, retain the record privately and flag the gap in the checkpoint. Send the email on time regardless.

The scheduler executes the procedure. GitHub preserves its history. To audit a change, compare the active ATLAS section with [the redacted snapshot](procedure.txt), check the most recent decision against its cited commit, then compare the private Sent copy with the template. Keep the snapshot and decision history aligned when changing the procedure.

## What’s New and RSS

The [archive](https://randosy.github.io/project-atlas/atlas/whats-new/) and [RSS feed](https://randosy.github.io/project-atlas/atlas/whats-new/feed.xml) are generated in the staged site by `python3 tools/build_atlas_news.py _site/atlas` during the site audit. The published `whats-new/whats-new.json` drives the homepage count. Never edit the generated files. The archive begins December 26, 2026. Add other releases to history.json using date, kind, title, path, image and summary. Paths are relative to the ATLAS root. Keep the original date and path stable. They identify each update for RSS readers and browser-local history. Combine same-day changes to the same destination. Each registered exhibit must have a dated record with a nonempty summary, existing image and working destination. A missing or duplicate update fails publication. Verify that the news link remains visible with the mobile menu closed. Opening the archive marks its entries seen on that browser only.
