# gstack for Data Science & Analytics: A Treatise

*What changes — and what doesn't — when the target shifts from shipping web applications to shipping trustworthy analysis.*

---

## 1. The Thesis

gstack exists to make a single AI agent session reliably produce professional-grade
output. For web development, "professional-grade" means: tested, reviewed, deployed,
monitored. For data science and analytics, "professional-grade" means something
fundamentally different: **reproducible, statistically valid, well-documented, and
honestly communicated.**

This isn't a reskin. The architecture survives, but nearly every component needs
rethinking — not because the engineering is wrong, but because the *failure modes*
are different. A web app that ships with a CSS bug is embarrassing. An analysis
that ships with a methodology bug makes decisions based on lies. The consequence
gradient is steeper and less visible.

---

## 2. The Fundamental Shift: Artifacts

### Web development artifacts

```
Source code → Tests → PR → Deploy → Monitor
     ↑                                  |
     └──────── feedback loop ───────────┘
```

The artifact is **code**. It's deterministic — same inputs, same outputs. Review means
reading diffs. QA means running tests. Shipping means deploying a binary. The artifact
is self-contained: you can read it and know what it does.

### Data science artifacts

```
Data → Exploration → Analysis → Narrative → Decision
  ↑        |             |           |           |
  |        ↓             ↓           ↓           ↓
  |    Notebook     Methodology   Report    Stakeholder
  |    (.ipynb)     (validity)    (.pdf)    (action taken)
  |                     |
  └──── pipeline ───────┘
```

The artifact is **an argument**. It's probabilistic — same code on different data
produces different conclusions. Review means evaluating methodology, not just syntax.
QA means checking that the data supports the claims. "Shipping" might mean publishing
a dashboard, deploying a model, presenting to a board, or merging a dbt PR.

The artifact is *not* self-contained. A notebook without its data, its environment,
and its narrative context is meaningless.

### What this means for gstack

Every skill must shift from asking "does the code work?" to asking "does the
analysis hold?" This is a harder question with fuzzier answers, which means the
skills need to be *more opinionated*, not less.

---

## 3. The Toolkit: What Replaces `browse` and `design`

### `browse` → `probe` (Data Profiling & Execution Engine)

The `browse` binary gives web-gstack headless browser access — navigate pages, take
snapshots, extract DOM. The analytics equivalent needs to:

| Capability | `browse` (web) | `probe` (analytics) |
|---|---|---|
| Execute in context | Load a URL in Chromium | Execute a notebook cell / SQL query |
| Snapshot state | Screenshot + DOM tree | Data profile + summary statistics |
| Navigate structure | Follow links, click buttons | Traverse tables, follow foreign keys |
| Extract content | CSS selectors on HTML | Column statistics, sample rows, schema |
| Validate output | Visual regression (pixel diff) | Statistical regression (distribution diff) |

`probe` is a CLI that wraps:

- **Jupyter kernel protocol** — execute cells, capture outputs, restart kernels
- **Data profiling** — column types, nulls, distributions, cardinality (like ydata-profiling but lighter)
- **SQL execution** — run queries against configured warehouses, return result summaries
- **Schema introspection** — list tables, columns, relationships, freshness timestamps
- **Visualization capture** — render matplotlib/plotly figures to images for review

Example commands:

```bash
probe profile data.csv                    # Column stats, missing values, distributions
probe profile --sql "SELECT * FROM users" # Same, but from a warehouse query
probe execute notebook.ipynb              # Run all cells, capture outputs
probe execute notebook.ipynb --cell 5     # Run through cell 5, return output
probe schema --warehouse snowflake        # List all accessible tables + freshness
probe lineage orders                      # Trace upstream dependencies of `orders` table
probe snapshot notebook.ipynb             # Full state: cell outputs + data profiles
probe diff snapshot-a.json snapshot-b.json  # Compare two notebook states
```

The `COMMAND_REFERENCE` resolver equivalent would import from `probe/src/commands.ts`
(or, since we're in Python-land now, `probe/commands.py`).

### `design` → `chart` (Visualization Critique & Generation)

The `design` binary generates UI mockups via GPT Image API. The analytics equivalent
critiques and generates *data visualizations*:

```bash
chart critique figure.png                 # Tufte-informed critique of a chart
chart suggest --data profile.json         # Recommend chart types for this data shape
chart generate --spec vega-lite.json      # Render a Vega-Lite spec to image
chart compare fig-a.png fig-b.png         # Side-by-side critique of two approaches
chart dashboard --layout spec.yaml        # Generate dashboard wireframe
```

The critique engine encodes data visualization principles (Tufte, Few, Wilkinson) the
same way the design binary encodes UI principles. It rejects the analytics equivalents
of "AI slop" (see Section 7).

---

## 4. The Skill Library: Every Skill Reimagined

### Direct translations (same intent, different domain)

| Web gstack | Analytics gstack | What changes |
|---|---|---|
| `/ship` | `/publish` | Deploys a notebook/dashboard/pipeline instead of a web app. Validates reproducibility before publishing. Generates a model card or analysis summary instead of a CHANGELOG entry. |
| `/review` | `/peer-review` | Reviews methodology and statistical validity, not just code quality. Checks for p-hacking, multiple comparisons, selection bias. Reads the narrative, not just the diff. |
| `/qa-only` | `/data-quality` | Profiles data for completeness, consistency, freshness. Detects schema drift, null spikes, distribution shifts. Reports but doesn't fix. |
| `/investigate` | `/root-cause` | Same systematic debugging, but for data anomalies: "why did revenue drop 15% on Tuesday?" Combines SQL exploration with hypothesis testing. |
| `/benchmark` | `/regression-detect` | Monitors pipeline performance (latency, row counts, cost) and model performance (accuracy, drift) over time. |
| `/canary` | `/drift-monitor` | Post-deploy monitoring for ML models or dashboards. Detects feature drift, prediction drift, data quality degradation. |
| `/cso` | `/privacy-audit` | PII detection, GDPR/CCPA compliance, differential privacy assessment, data retention policy enforcement. |
| `/design-review` | `/viz-review` | Critiques charts and dashboards using data visualization principles. Checks for misleading scales, inappropriate chart types, accessibility. |
| `/plan-ceo-review` | `/stakeholder-review` | Reviews whether an analysis answers the business question. Checks that the narrative is clear and the recommendations are actionable. |
| `/plan-eng-review` | `/methodology-review` | Reviews statistical methodology: sample sizes, test selection, assumption validation, effect sizes. |

### New skills with no web equivalent

#### `/eda` — Exploratory Data Analysis

The most common starting point in data work has no equivalent in web development.
This skill guides systematic exploration of a new dataset:

```
Phase 1: Schema & Shape
  - Row count, column types, primary keys
  - Null patterns, cardinality per column
  - Date range and granularity

Phase 2: Univariate Distributions
  - Numeric: mean, median, std, skew, outliers (IQR method)
  - Categorical: top values, frequency distribution, rare categories
  - Temporal: seasonality, trend, gaps

Phase 3: Bivariate Relationships
  - Correlation matrix (numeric pairs)
  - Contingency tables (categorical pairs)
  - Time series decomposition (temporal + numeric)

Phase 4: Data Quality Assessment
  - Duplicate detection
  - Referential integrity (foreign key violations)
  - Business rule validation (e.g., end_date > start_date)

Phase 5: Summary & Hypotheses
  - Key findings, written in plain language
  - Hypotheses for further investigation
  - Data quality issues to resolve before analysis
```

This skill is the analytics equivalent of `/investigate` — but it runs *before* you
have a question, not after you have a bug.

#### `/experiment` — A/B Test Analysis

Experiment analysis has enough domain-specific pitfalls to warrant a dedicated skill:

- **Pre-analysis:** Power calculation, metric selection, guardrail definition
- **During:** Sequential testing (peeking correction), Sample Ratio Mismatch detection
- **Post-analysis:** Effect size + confidence intervals (not just p-values), heterogeneous treatment effects, practical significance vs. statistical significance
- **Report:** Executive summary with explicit recommendation, methodology appendix

The skill should refuse to call a result "significant" without reporting the effect
size, confidence interval, and practical significance threshold.

#### `/lineage` — Data Lineage Tracing

"Where does this number come from?" is the analytics equivalent of "where is this
function called?" This skill traces data lineage:

```
Input: a metric, a column, or a dashboard tile
Output: the full dependency chain

  raw.stripe_charges (Snowflake, loaded by Fivetran, 6h lag)
    → staging.stg_charges (dbt model, daily refresh)
      → marts.revenue (dbt model, joins with stg_customers)
        → dashboard.revenue_tile (Looker, cached 1h)
```

Combines: warehouse metadata, dbt manifest.json, BI tool API, orchestrator DAG.

#### `/model-card` — ML Model Documentation

Generates a standardized model card (per Mitchell et al., 2019):

- Model details (architecture, training data, version)
- Intended use and out-of-scope uses
- Performance metrics (disaggregated by subgroup)
- Ethical considerations and limitations
- Caveats and recommendations

This is the analytics equivalent of `/document-release` — documentation that ships
alongside the artifact.

#### `/validate-sql` — SQL Review

SQL is the lingua franca of analytics. This skill reviews SQL for:

- Correctness: JOIN fanout detection, GROUP BY errors, NULL handling
- Performance: missing indexes, full table scans, Cartesian products
- Readability: CTEs vs. subqueries, naming conventions, comment quality
- Warehouse-specific: Snowflake clustering keys, BigQuery partitioning, Redshift sort keys

---

## 5. The Template System: Why Python and Jinja2 Win Here

### The argument for switching runtimes

gstack uses Bun/TypeScript with regex replacement because the rest of the codebase is
TypeScript — the generator imports live data from the `browse` source code. This is the
right choice for web-gstack.

Analytics-gstack has no TypeScript codebase to share imports with. The data science
ecosystem is overwhelmingly Python. The people writing and maintaining skills are
Python developers. The tools the skills invoke (pandas, scikit-learn, dbt, jupyter)
are Python tools.

Using TypeScript for the template system would create a jarring cognitive split: write
skills in Markdown that tell an AI to write Python, but maintain the skill *generator*
in TypeScript. Every contributor would need two runtime environments. Every debugging
session would cross a language boundary.

**Python is the correct choice for analytics-gstack.** Not because Python is better than
TypeScript in the abstract, but because the entire ecosystem gravity points there.

### The argument for Jinja2 (instead of raw regex)

For web-gstack, the regex approach is elegant because resolvers are complex (they compose
prose sections, import live code, handle multi-host path rewriting). The templates are
simple — just content with `{{TOKEN}}` slots.

Analytics-gstack templates would need more in-template logic:

```jinja2
{# Conditional sections based on data platform #}
{% if platform == 'snowflake' %}
## Snowflake-Specific Checks
- Clustering key alignment with query patterns
- Warehouse auto-suspend configuration
{% elif platform == 'bigquery' %}
## BigQuery-Specific Checks
- Partition pruning effectiveness
- Slot utilization during peak hours
{% endif %}

{# Iterate over registered data quality checks #}
## Data Quality Checks
{% for check in quality_checks %}
### {{ check.name }}
{{ check.description }}
**Severity:** {{ check.severity }}
**SQL:** `{{ check.query }}`
{% endfor %}
```

This kind of iteration and conditional rendering is awkward to push into resolver
functions. The template *wants* to express structure — "for each check, render this
block." Jinja2 is built for exactly this. The regex approach would require the resolver
to pre-render the entire block as a string, losing the visual structure of the template.

### The hybrid architecture

The best design is probably hybrid — Jinja2 for template rendering, but with
Python resolver functions for complex logic:

```python
# resolvers/data_quality.py
def generate_quality_checks(ctx: TemplateContext) -> list[dict]:
    """Returns structured data, not a pre-rendered string."""
    checks = [
        {"name": "Null Rate", "description": "...", "severity": "warning", "query": "..."},
        {"name": "Freshness", "description": "...", "severity": "critical", "query": "..."},
    ]
    if ctx.platform == "snowflake":
        checks.append({"name": "Clone Staleness", ...})
    return checks

# gen_skill_docs.py
env = jinja2.Environment(loader=jinja2.FileSystemLoader("templates/"))
template = env.get_template("data-quality/SKILL.md.tmpl")
output = template.render(
    quality_checks=generate_quality_checks(ctx),
    platform=ctx.platform,
    preamble=generate_preamble(ctx),
)
```

Resolvers return **structured data** (lists, dicts) instead of pre-rendered strings.
Jinja2 handles the rendering. This is cleaner than either pure regex or pure Jinja2.

### The TemplateContext for analytics

```python
@dataclass
class TemplateContext:
    skill_name: str
    tmpl_path: str
    platform: str          # snowflake | bigquery | postgres | databricks | duckdb
    orchestrator: str      # airflow | dagster | prefect | none
    notebook_runtime: str  # jupyter | colab | databricks | hex
    bi_tool: str           # looker | tableau | metabase | streamlit | none
    ml_framework: str      # sklearn | pytorch | xgboost | none
    preamble_tier: int     # 1-4
    benefits_from: list[str]
```

More context fields because the analytics ecosystem is more fragmented than the web
ecosystem. Web development has converged on a few stacks (React/Next, Rails, Django).
Analytics has a Cambrian explosion of tools at every layer, and skills must adapt to
all of them.

---

## 6. The Preamble: New Tier System

### Web-gstack tiers (for comparison)

| Tier | Adds |
|---|---|
| T1 | Voice, completeness principle, AskUserQuestion format, repo mode |
| T2 | + Search-before-building, test failure triage |
| T3 | + Everything in T2 (current max for most skills) |
| T4 | + Adversarial review, plan verification |

### Analytics-gstack tiers

| Tier | Adds | Rationale |
|---|---|---|
| **T1: Foundations** | Reproducibility standards, environment detection, data quality basics, citation requirements | Every analysis must be reproducible and grounded. |
| **T2: + Methodology** | Statistical rigor guidelines, visualization standards, documentation templates, assumption validation | Analysis without methodology is just storytelling. |
| **T3: + Communication** | Stakeholder communication guidelines, uncertainty presentation, recommendation framing, executive summary patterns | The analysis isn't done until the audience understands it. |
| **T4: + Governance** | Data lineage requirements, privacy compliance, model cards, audit trails, bias detection | Regulated industries and ML production systems. |

### T1: Foundations (always included)

```markdown
## Reproducibility Standard

Every analysis must be reproducible by a different person on a different machine.
This means:

1. **Environment is declared.** requirements.txt, conda environment.yml, or
   pyproject.toml — pinned versions, not ranges.
2. **Data sources are documented.** Table names, query timestamps, file paths,
   API endpoints. If data was filtered, the filter is recorded.
3. **Random seeds are set.** Any stochastic process (sampling, model training,
   cross-validation) uses an explicit seed.
4. **Execution order is linear.** Notebooks run top-to-bottom. No "run cell 7,
   then cell 3, then cell 12." If you catch yourself doing this, refactor.

When the user says "it works on my machine," the answer is: "show me the
environment file and I'll make it work on any machine."
```

```markdown
## Data Quality Reflex

Before ANY analysis, profile the data. This is not optional and not a separate step —
it is the first 60 seconds of every task.

- Row count + date range (is this the data you think it is?)
- Null rate per column (>5% nulls = investigate before proceeding)
- Cardinality of join keys (1:1? 1:many? many:many? — wrong assumption = wrong results)
- Distribution of the target variable (imbalanced? truncated? bimodal?)

If you skip profiling and the analysis is wrong because of a data issue you would have
caught in 60 seconds, that is a skill failure, not a data failure.
```

### T2: Methodology (added for analytical skills)

```markdown
## Statistical Rigor

1. **State the hypothesis before looking at the data.** Post-hoc hypotheses are
   not hypotheses — they are observations. Label them as such.
2. **Report effect sizes, not just p-values.** A p-value of 0.001 with an effect
   size of 0.01% is not a meaningful finding. Always include: effect size,
   confidence interval, practical significance threshold.
3. **Correct for multiple comparisons.** If you test 20 hypotheses, one will be
   "significant" by chance. Use Bonferroni, Holm, or FDR correction. State which.
4. **Validate assumptions.** Every statistical test has assumptions (normality,
   independence, equal variance). Check them. If they're violated, use a
   non-parametric alternative or state the limitation.
5. **Report negative results.** "We found no significant difference" is a finding.
   Don't bury it. Don't keep testing until something is significant.
```

```markdown
## Visualization Standards

Charts exist to communicate, not to decorate. Every chart must answer exactly one
question. If you can't state the question the chart answers, delete the chart.

Required elements on every chart:
- Title that states the finding, not the metric ("Revenue recovered after Q3 dip"
  not "Revenue by Quarter")
- Labeled axes with units
- Source annotation (table name, date range, filters applied)
- Legend only if there are multiple series

Forbidden without explicit justification:
- Dual Y-axes (use two charts instead)
- Pie charts with more than 4 slices (use bar chart)
- 3D anything (always worse than 2D)
- Truncated Y-axis (start at zero unless you explain why not)
```

### T3: Communication (added for stakeholder-facing skills)

```markdown
## Stakeholder Communication

Analysts are translators. The analysis is written in statistics; the audience
speaks in decisions. Your job is to bridge the gap without losing precision.

Structure every deliverable as:
1. **One sentence:** What did we find? (The headline.)
2. **One paragraph:** Why does it matter? What should we do? (The recommendation.)
3. **One page:** How do we know? (The methodology, simplified.)
4. **Appendix:** Full methodology, code, data sources. (For peer review.)

Rules:
- Never present uncertainty as a footnote. If the confidence interval is wide,
  that IS the finding: "we don't know yet, and here's what data we'd need."
- Never say "the data shows" — say "we observed" or "the analysis suggests."
  Data doesn't show anything; analysts interpret data.
- Quantify everything. "Revenue increased significantly" is meaningless.
  "Revenue increased 12% ($1.4M) quarter-over-quarter, p < 0.01" is a finding.
```

### T4: Governance (added for regulated/production contexts)

```markdown
## Data Governance

1. **Lineage is mandatory.** Every metric in a dashboard, every feature in a model,
   every number in a report must trace back to a source table with a documented
   transformation chain.
2. **PII is handled explicitly.** Before any analysis, inventory PII columns. Apply
   masking, hashing, or aggregation before the data leaves the warehouse. Log who
   accessed what.
3. **Model cards are required for production models.** No model goes to production
   without a model card documenting: training data, evaluation metrics (disaggregated
   by demographic), intended use, known limitations, and update cadence.
4. **Retention policies are enforced.** Data has an expiration date. If the analysis
   uses data older than the retention policy, flag it.
```

---

## 7. The Analytics Anti-Slop Blacklist

Web-gstack has `AI_SLOP_BLACKLIST` — 10 patterns that AI-generated UIs fall into.
Analytics-gstack needs an equivalent for AI-generated analysis:

### The 12 Analytics Anti-Patterns

1. **The correlation-causation leap.** "Users who complete onboarding have 3x higher
   retention" → AI concludes "improve onboarding to increase retention." No. That's
   selection bias until you run an experiment.

2. **The pie chart reflex.** AI defaults to pie charts for any categorical breakdown.
   Pie charts are almost never the right choice. Bar charts are almost always better.
   (Exception: exactly 2-3 parts of a whole where the proportions matter more than
   the values.)

3. **The rainbow dashboard.** Every chart a different color, no consistent palette,
   no semantic meaning to color choices. A dashboard should use 2-3 colors max, with
   color encoding meaning (red = bad, green = good, gray = context).

4. **The vanity metric highlight.** AI gravitates toward the biggest number, the most
   impressive-looking chart, the hockey-stick graph — regardless of whether it answers
   the actual business question. "Total users" is not interesting; "active users who
   completed a purchase" is.

5. **The missing denominator.** "500 support tickets last month!" Sounds bad. Out of
   how many users? Is that up or down? What's the baseline? AI-generated analyses
   love absolute numbers because they're dramatic. Good analyses always show rates.

6. **The unqualified average.** Reporting `mean` without `median`, standard deviation,
   or distribution shape. If the distribution is skewed (and in analytics, it almost
   always is), the mean is misleading. Always show the distribution or at minimum
   report both mean and median.

7. **The cherry-picked time range.** Picking a start date that makes the trend look
   good. AI doesn't do this maliciously, but it does default to "last 30 days" or
   "this quarter" without asking whether that range is representative. Always show
   enough history to see the pattern.

8. **The p-value parade.** Running 20 statistical tests and reporting the 3 that were
   "significant" (p < 0.05). Without multiple comparison correction, 1 in 20 tests
   will be significant by chance. AI loves finding patterns — that's literally what it
   does — so it will over-report significance unless constrained.

9. **The false precision.** "Churn rate: 4.2873%." The data has +-2% noise in it. The
   extra decimal places are not information — they are false confidence. Report to the
   precision your data supports.

10. **The insight-free summary.** "Revenue was $4.2M in Q1, up from $3.8M in Q4."
    That's not an insight — that's a number with a direction. An insight would be:
    "Revenue growth accelerated in Q1 driven by enterprise upsells (+$300K), while
    SMB churn continued to worsen (-$80K net). If SMB churn isn't addressed, Q2
    growth will flatten."

11. **The spaghetti line chart.** Eight time series on one chart with a legend that
    requires squinting. If you have more than 3-4 lines, either facet into small
    multiples or highlight the one that matters and gray out the rest.

12. **The "interesting" without "actionable."** AI finds patterns everywhere. Not
    every pattern matters. Before including a finding, answer: "What would someone
    do differently because of this?" If the answer is "nothing," cut it.

---

## 8. Safety: From OWASP to Data Governance

### Web-gstack safety hooks

```yaml
hooks:
  - event: Bash
    matcher: "Bash"
    command: "check for rm -rf, DROP TABLE, force-push"
```

### Analytics-gstack safety hooks

The risk surface is different. The catastrophic actions aren't `rm -rf` — they're:

```yaml
hooks:
  # Prevent accidental writes to production databases
  - event: Bash
    matcher: "Bash"
    check: |
      Reject any command containing:
      - INSERT/UPDATE/DELETE/DROP/TRUNCATE against production schemas
      - COPY INTO / LOAD DATA targeting production
      - dbt run --target prod (without explicit --select)
      Allow: SELECT, EXPLAIN, SHOW, DESCRIBE (read-only operations)

  # Prevent PII leakage
  - event: Write
    matcher: "Write"
    check: |
      Scan output files for PII patterns:
      - Email addresses, phone numbers, SSNs
      - Full names paired with other identifying info
      - IP addresses, device IDs, session tokens
      Flag and require confirmation before writing.

  # Prevent model deployment without validation
  - event: Bash
    matcher: "Bash"
    check: |
      Reject model deployment commands unless a model card exists
      and evaluation metrics are documented:
      - mlflow models serve
      - sagemaker deploy
      - vertex ai deploy
```

### The `/privacy-audit` skill (replacing `/cso`)

The web `/cso` skill checks for OWASP Top 10 and STRIDE threats. The analytics
equivalent checks for:

1. **PII Inventory** — Catalog all columns containing personally identifiable
   information. Flag any PII that's unmasked in non-production environments.

2. **Access Control Review** — Who can query what? Are role-based access controls
   enforced at the warehouse level? Are there service accounts with overly broad
   permissions?

3. **Data Retention Compliance** — Is data older than the retention policy still
   queryable? Are deletion/anonymization pipelines running on schedule?

4. **Cross-Border Data Flows** — Does data move between regulatory jurisdictions?
   (EU data processed in US → GDPR implications)

5. **Re-identification Risk** — Can "anonymized" datasets be re-identified by
   combining fields? (Zipcode + birthdate + gender identifies 87% of Americans.)

6. **Model Fairness Audit** — Does the model perform differently across demographic
   groups? Are protected attributes (or proxies for them) used as features?

7. **Logging & Auditability** — Are data access events logged? Can you reconstruct
   who queried what data and when?

---

## 9. The Hard Problems: What's Genuinely Different

Some differences between web-gstack and analytics-gstack are superficial renames.
These are the ones that aren't — the problems that require fundamentally different
thinking.

### 9.1 Notebooks are not files

A `.py` file is static text. A `.ipynb` file is a JSON document containing code cells,
output cells (which may include images, HTML, DataFrames), execution counters, and
kernel metadata. This creates problems:

- **"Reviewing a notebook" means reviewing outputs, not just code.** A cell that
  produces a chart — did the chart look right? The code might be correct but the
  visualization misleading.
- **Notebooks have hidden state.** Cell 5 might depend on a variable defined in cell
  3 but deleted from cell 3 during iteration. The notebook "works" because the variable
  is still in kernel memory, but it won't reproduce from a clean run.
- **Git diffs on notebooks are useless.** JSON diffs on .ipynb files are unreadable.
  Tools like nbstripoutput and ReviewNB exist, but they're not universal. Skills need
  to handle both stripped and unstripped notebooks.

**Architecture implication:** The `probe` binary needs a `probe lint notebook.ipynb`
command that checks for: out-of-order execution, undefined variable dependencies,
missing imports, cells with no output (forgot to run), and cells with stale output
(code changed after last run).

### 9.2 Correctness is probabilistic

Web tests are boolean: pass or fail. Data tests are probabilistic: "the mean is
within 2 standard deviations of the expected value" or "the distribution hasn't
shifted by more than 0.1 KL divergence."

This means the `/data-quality` skill can't just report pass/fail — it needs to report
*confidence*, *severity*, and *trend*. A null rate of 3% isn't a problem. A null rate
that was 0.1% yesterday and is 3% today is a critical alert. Same number, completely
different interpretation.

**Architecture implication:** Quality checks need baselines and history. The `probe`
binary needs a `probe baseline save` / `probe baseline compare` workflow that stores
historical profiles and computes deltas.

### 9.3 The audience is non-technical

Web-gstack's output audience is other developers. They read code, understand diffs,
and know what a test failure means.

Analytics-gstack's primary output audience is often business stakeholders: executives,
product managers, marketers, ops teams. They don't read code. They read charts,
tables, and prose. They want answers, not methodology.

This means every analytics skill needs a **dual-output mode:**

1. **Technical output:** Full methodology, code, statistical details (for peer review)
2. **Executive output:** Headline finding, key chart, recommendation, one page max

The `/publish` skill (replacing `/ship`) needs to generate both and route them
appropriately — the technical version to the team's notebook repository, the executive
version to the stakeholder's inbox or dashboard.

### 9.4 Reproducibility vs. freshness tension

Web code is version-controlled and deterministic. Data is live and changing. This
creates a fundamental tension:

- **Reproducibility requires freezing data.** "This analysis was run on a snapshot
  of the orders table from 2026-03-15."
- **Business value requires freshness.** "What does the dashboard show *right now*?"

Web-gstack doesn't face this tension — code is code. Analytics-gstack needs skills
that handle both modes:

- **Exploratory mode:** Use live data, accept non-reproducibility, optimize for speed.
- **Publication mode:** Snapshot data, pin versions, generate a reproducibility manifest.

The `/publish` skill should refuse to publish an analysis that references live data
without a snapshot. The `/eda` skill should default to live data but warn when
findings might not reproduce.

### 9.5 The long feedback loop

In web development, you change code → run tests → see results in seconds. In data
science, you change a model → train for 20 minutes → evaluate → discover you need
different features → repeat. The feedback loop is 10-100x longer.

This affects skill design: skills can't assume they'll "run the tests" and get
results immediately. They need to be designed for asynchronous, long-running workflows
where the agent kicks off a training run, monitors progress, and reconvenes when
results are ready.

**Architecture implication:** The session runner needs a "checkpoint and resume"
pattern. A `/model-eval` skill might span multiple agent sessions: one to set up
the experiment, one to analyze results after training completes.

---

## 10. Architecture: The Project Structure

```
gstack-analytics/
├── probe/               # Data profiling & execution engine (replaces browse/)
│   ├── src/
│   │   ├── commands.py  # Command registry
│   │   ├── profile.py   # Data profiling engine
│   │   ├── notebook.py  # Jupyter kernel interaction
│   │   ├── sql.py       # SQL execution + schema introspection
│   │   └── lineage.py   # Data lineage tracing
│   ├── tests/
│   └── dist/
├── chart/               # Visualization critique & generation (replaces design/)
│   ├── src/
│   │   ├── critique.py  # Chart critique engine (Tufte/Few rules)
│   │   ├── suggest.py   # Chart type recommendation
│   │   └── render.py    # Vega-Lite → image rendering
│   ├── tests/
│   └── dist/
├── templates/           # Jinja2 skill templates (replaces *.tmpl in root)
│   ├── base.md.j2       # Shared base template
│   ├── publish/
│   ├── peer-review/
│   ├── data-quality/
│   ├── eda/
│   ├── experiment/
│   ├── root-cause/
│   ├── viz-review/
│   ├── lineage/
│   ├── model-card/
│   ├── validate-sql/
│   ├── privacy-audit/
│   ├── drift-monitor/
│   ├── regression-detect/
│   ├── stakeholder-review/
│   └── methodology-review/
├── resolvers/           # Python resolver functions
│   ├── __init__.py
│   ├── types.py         # TemplateContext dataclass
│   ├── preamble.py      # Tier-based preamble composition
│   ├── data_quality.py  # Quality check definitions
│   ├── statistics.py    # Statistical methodology sections
│   ├── visualization.py # Chart standards and anti-patterns
│   └── governance.py    # Privacy, lineage, model cards
├── tests/
│   ├── test_validation.py      # Template validation (pytest, free)
│   ├── test_gen_docs.py        # Generator quality checks (free)
│   ├── test_llm_eval.py        # LLM-as-judge (paid)
│   └── test_e2e_*.py           # E2E via claude -p (paid)
├── gen_skill_docs.py    # Main generator (Jinja2 + resolvers)
├── pyproject.toml       # Project config (replaces package.json)
├── SKILL.md             # Root skill (generated)
├── SKILL.md.j2          # Root template (source of truth)
└── ETHOS.md             # Builder philosophy (same spirit, different domain)
```

### The build command

```bash
# Python equivalent of `bun run gen:skill-docs`
python gen_skill_docs.py                    # Generate all SKILL.md files
python gen_skill_docs.py --dry-run          # Freshness check (CI)
python gen_skill_docs.py --platform bigquery  # Platform-specific generation
pytest tests/                               # Run all tests
```

### pyproject.toml (replaces package.json)

```toml
[project]
name = "gstack-analytics"
requires-python = ">=3.11"
dependencies = [
    "jinja2>=3.1",
    "click>=8.0",
    "pyyaml>=6.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.0",
    "pytest-timeout",
]
probe = [
    "jupyter-client>=8.0",
    "pandas>=2.0",
    "sqlalchemy>=2.0",
    "plotly>=5.0",
]
chart = [
    "vl-convert-python>=1.0",
    "pillow>=10.0",
]

[project.scripts]
gen-skill-docs = "gen_skill_docs:main"
probe = "probe.cli:main"
chart = "chart.cli:main"
```

---

## 11. What Stays the Same

For all the differences, the core philosophy is identical:

1. **Templates are the source of truth.** Never edit generated files. Edit the template,
   regenerate, commit both.

2. **Skills are opinionated.** They encode best practices and refuse to produce mediocre
   output. Web-gstack refuses to ship untested code. Analytics-gstack refuses to
   publish unreproducible analysis.

3. **The completeness principle holds.** "Boil the lake" applies to analysis too:
   validate the whole pipeline, not just the query that broke. Profile the whole
   dataset, not just the column you need. Run the full notebook, not just the cell
   you changed.

4. **Safety hooks protect against catastrophic mistakes.** The specific mistakes differ
   (DROP TABLE vs. PII leak), but the architecture — intercept before execute, flag
   before proceed — is the same.

5. **The tier system scales complexity.** Simple skills get a light preamble. Complex
   skills get the full governance framework. The mechanism is identical; the content
   changes.

6. **Anti-slop enforcement matters.** AI agents produce pattern-matching output by
   default. Left unconstrained, they produce the median of their training data. The
   blacklist forces them off the beaten path — whether that's purple gradient UIs or
   pie-chart-heavy dashboards.

7. **Dual-host output.** The same template produces output for multiple AI agent
   platforms. The specific platforms might change (Claude Code + Codex → Claude Code
   + Cursor → whatever comes next), but the multi-target architecture is durable.

---

## 12. The Meta-Lesson

The deepest insight from this exercise is that **gstack's architecture is
domain-agnostic; its content is domain-specific.** The template-resolver-generator
pipeline, the tier system, the safety hooks, the anti-slop blacklist, the dual-host
output — these are patterns that transfer to any domain where AI agents produce
professional work.

What changes is:
- What "quality" means (test coverage → statistical validity)
- What "shipping" means (deploy → publish)
- What "safety" means (XSS → PII exposure)
- What "slop" looks like (purple gradients → pie chart reflexes)
- What tools the agent needs (browser → data profiler)

The machine that produces skills is the same. The skills themselves are completely
different. That's the mark of good architecture — the frame holds when you swap
the paintings.
