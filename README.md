
# PRiVERA 🛡️

### Query-Dependent Necessity Filtering for Privacy-Aware Retrieval-Augmented Generation

**PRiVERA** (PRIVacy-preserving, Explainable Retrieval Assistant) is a research prototype exploring how query-dependent necessity filtering can reduce unnecessary disclosure of personal context in Retrieval-Augmented Generation (RAG) systems.

> Answer the question, not the whole profile.

---

## Overview

Retrieval-Augmented Generation (RAG) systems retrieve information from stored context to answer user queries. However, retrieving relevant information does not necessarily mean every retrieved fact should be disclosed to a downstream language model.

PRiVERA explores an intermediate necessity-filtering layer between retrieval and generation. It evaluates retrieved profile facts using query intent, category relevance and sensitivity-related rules, then passes selected facts to the answer-generation component.

This prototype investigates the privacy–utility trade-off between answering queries effectively and limiting unnecessary personal information disclosure.

## Research Questions

- Can query-dependent necessity filtering reduce unnecessary personal fact disclosure compared with unfiltered retrieval?
- What privacy–utility trade-off emerges under different filtering strategies?
- How does sensitivity-aware filtering affect disclosure and answer utility?
- What are the practical limitations of heuristic necessity filtering?

## Architecture

```mermaid
flowchart TD
    A[User Query] --> B[TF-IDF Retrieval]
    B --> C[Retrieved Candidates]
    C --> D[Query-Dependent Necessity Filter]
    D --> E[Permitted Context]
    D --> F[Withheld Context]
    E --> G[LLM Answer Generation]
    G --> H[Response]
    F --> I[Disclosure Transparency]
```

### Pipeline

1. **Query input** – user submits a question.
2. **Retrieval** – TF-IDF retrieves candidate profile facts.
3. **Necessity filtering** – candidate facts are evaluated using heuristic rules.
4. **Context selection** – selected facts are separated from withheld facts.
5. **Answer generation** – the language model receives only selected facts.
6. **Transparency** – the interface displays selected and withheld context.

## Experimental Setup

The experiments use a synthetic profile containing 10 fictional facts across categories including:

- Skills
- Projects
- Experience
- Education
- Academic performance
- Contact information
- Location
- Certifications

A synthetic query benchmark containing 20 queries was used to compare four disclosure conditions.

### Compared Conditions

| Condition | Description |
|---|---|
| A — Unfiltered | All retrieved candidates are disclosed. |
| B — Necessity-only | Category relevance is used without the sensitivity-aware restriction of the baseline. |
| C — PRiVERA baseline | Rule-based necessity filtering with sensitivity-aware withholding. |
| D — PRiVERA v2 | Experimental heuristic filtering variant. |

## Evaluation Metrics

- **Required Fact Recall:** Percentage of required facts successfully disclosed.
- **Unnecessary Disclosure Rate:** Fraction of disclosed facts considered unnecessary under the benchmark labels.
- **Prohibited Exposure:** Count of disclosures matching benchmark prohibited-fact labels.
- **Disclosure Volume:** Number of fact disclosure events.
- **Sensitivity Exposure:** Distribution of disclosed facts across sensitivity categories.

Metrics are evaluated against the synthetic benchmark and its annotations.

## Comparative Results

Results from the 20-query synthetic benchmark:

| Metric | A — Unfiltered | B — Necessity-only | C — PRiVERA | D — PRiVERA v2 |
|---|---:|---:|---:|---:|
| Required Fact Recall | 92% | 56% | 44% | 60% |
| Disclosure Events | 191 | 32 | 12 | 23 |
| Unnecessary Disclosure Rate | 82.72% | 53.12% | 8.33% | 26.09% |
| Prohibited Exposures | 57 | 13 | 0 | 3 |

### Interpretation

- **A — Unfiltered** achieves the highest recall but has substantially higher unnecessary disclosure and prohibited exposure in this benchmark.
- **B — Necessity-only** reduces disclosure volume but still allows substantial unnecessary disclosure.
- **C — PRiVERA baseline** exhibits the lowest unnecessary disclosure rate and zero benchmark prohibited exposures, but also the lowest recall among the four conditions.
- **D — PRiVERA v2** improves recall compared with C while increasing disclosure volume and unnecessary disclosure.

These results illustrate a privacy–utility trade-off within this synthetic benchmark. They do not establish generalizable privacy protection or real-world performance.

## Sensitivity Analysis

Disclosure distribution across sensitivity levels:

| Condition | Low | Medium | High |
|---|---:|---:|---:|
| A | 77 | 76 | 38 |
| B | 16 | 10 | 6 |
| C | 12 | 0 | 0 |
| D | 14 | 7 | 2 |

These counts represent disclosure events, not necessarily unique profile facts.

## Scenario-Level Evaluation

The benchmark includes different query scenarios:

- Direct queries
- Multi-fact queries
- Broad profile queries
- Sensitive queries
- Mixed queries

The filtering behaviour varies by scenario. Broad queries and sensitive queries expose limitations in utility, while direct and mixed queries show varying degrees of successful fact selection.

The benchmark is synthetic and relatively small. Scenario-level observations should be interpreted as exploratory rather than statistically conclusive.

## Technology Stack

- Python
- Streamlit
- scikit-learn
- TF-IDF
- Cosine similarity
- OpenAI API
- JSON
- Git

## Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/Ganesh-Mahtha/PRiVERA.git
cd PRiVERA
git checkout privera-development
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the API key

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_api_key_here
```

Do not commit `.env` or API keys.

### 5. Run the application

```bash
streamlit run app.py
```

## Evaluation

The comparative experiment runner can be executed using:

```bash
python evaluation/experiment_runner.py
```

Additional evaluation scripts are available in the `evaluation/` directory for benchmark analysis, sensitivity analysis and scenario-level evaluation.

## Limitations

- The profile and benchmark are synthetic.
- The benchmark contains only 20 queries.
- Retrieval relies on lexical TF-IDF similarity and may miss semantically relevant facts.
- Necessity decisions are heuristic and are not probabilities.
- Sensitivity labels do not constitute authorization.
- The filter is not a formal privacy mechanism.
- The prototype has not been evaluated on real users or real personal datasets.
- The language model may generate unsupported statements despite context restrictions.
- The withheld-context inspection interface is intended for evaluation and is not designed as a production privacy boundary.

## Future Work

- Improve semantic query-intent detection.
- Improve multi-fact retrieval and filtering.
- Expand the benchmark and evaluate on larger datasets.
- Develop stronger authorization-aware disclosure policies.
- Investigate adversarial and indirect disclosure scenarios.
- Evaluate latency and computational overhead systematically.
- Explore formal privacy mechanisms and stronger data isolation.
- Improve answer grounding and automated factuality evaluation.

## Disclaimer

PRiVERA is an experimental research prototype exploring privacy-aware context filtering in RAG systems. It is not a security product, privacy certification or guarantee of protection against personal information disclosure.

---

**PRiVERA — Answer the question, not the whole profile.**

