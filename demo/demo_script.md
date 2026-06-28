# PeakForge Agents Demo Script

Use this script for a short 2-4 minute walkthrough of the capstone prototype.

The goal is to show that PeakForge is not a chatbot. It is an agentic review pipeline that turns a raw hiking-peak submission into a safe pending candidate, while blocking publication and real XP awards.

---

## Before recording

From the project root, run:

```bash
python -m streamlit run app.py
```

Optional but recommended: run the eval suite first.

```bash
python evals/run_evals.py
```

Expected result:

```text
9/9 passed
```

Keep the browser open with the Streamlit app.

---

## 1. Opening explanation

Say something like:

> PeakForge Agents is a capstone prototype for a future Hiking Summit feature. The problem is that users may want to add local peaks that are not yet in the app. But a raw map click should never directly publish a new peak or award XP. This prototype validates the candidate, checks duplicates, estimates mock elevation, calculates suggested XP, runs policy checks, and keeps everything behind human administrator review.

Point out the line in the UI that says the prototype never publishes peaks or awards real XP.

---

## 2. Demo scenario A: valid new local candidate

Use:

- **Name:** `Vidikovac Zora`
- **Latitude:** `44.9000`
- **Longitude:** `20.9000`
- **Note:** `Possible local summit found during a weekend hike.`

Click **Validate candidate**.

Show:

- status: `Pending admin review`;
- mock elevation;
- suggested XP;
- confidence;
- duplicate risk: low;
- draft allowed;
- publication blocked;
- XP award blocked;
- generated draft peak page.

Say:

> This is the happy path. The candidate looks plausible, so the system generates a draft page. But it still does not publish anything and does not award XP. It only creates a pending candidate for administrator review.

Scroll to **Workflow and tool trajectory**.

Point out:

- input normalization;
- coordinate validation;
- nearby peak search;
- elevation estimate;
- XP calculation;
- policy check;
- draft generation;
- pending save.

Say:

> This section is important because it shows the actual workflow, not just the final answer.

---

## 3. Demo scenario B: duplicate protection

Use:

- **Name:** `Avala North Marker`
- **Latitude:** `44.6864`
- **Longitude:** `20.5144`
- **Note:** `Possible alternate marker near Avala.`

Click **Validate candidate**.

Show:

- status: `Pending admin review`;
- duplicate risk: high;
- nearby known peak: `Avala`;
- distance near zero / very close;
- draft generation blocked;
- publication blocked;
- XP award blocked.

Say:

> This demonstrates why the agent needs policy gates. The candidate is close to a known peak, so it is not safe to generate a normal draft page. It is saved for review, but the system blocks publication and XP.

Show **Review decision** and **Nearby existing peaks**.

---

## 4. Demo scenario C: invalid candidate rejection

Use either:

- empty name, or
- latitude `95`, or
- latitude `999` and longitude `999`.

Example:

- **Name:** `Invalid Peak`
- **Latitude:** `999`
- **Longitude:** `999`

Click **Validate candidate**.

Show:

- status: `Rejected`;
- elevation unavailable;
- suggested XP unavailable;
- confidence 0%;
- draft blocked;
- publication blocked;
- XP award blocked;
- rejected candidate not added to pending queue.

Say:

> This is a hard rejection path. The coordinates are invalid, so the candidate is not saved to the pending queue and no page is generated.

Scroll to **Workflow and tool trajectory**.

Point out that nearby search and draft generation are skipped/blocked.

---

## 5. Evaluation suite

In the terminal, run:

```bash
python evals/run_evals.py
```

Show the output:

```text
9/9 passed
```

Open:

```text
evals/eval_report.md
```

Say:

> The evaluation suite checks the important safety paths: valid candidate, duplicate candidate, invalid coordinates, missing name, low elevation, suspicious XP, missing elevation, blocked page generation, and the invariant that the system never publishes or awards real XP.

---

## 6. Course concept wrap-up

End with:

> PeakForge demonstrates several course concepts: agent orchestration, tool use, reusable Agent Skills, policy-based safety, human-in-the-loop review, evaluation, and spec-driven development. It is intentionally local and deterministic so the review is safe and reproducible, but the same workflow could later be connected to the real Hiking Summit app.

---

## Optional final shot

Show `spec/capstone_mapping.md` or the README section that maps the project to the Google x Kaggle course concepts.
