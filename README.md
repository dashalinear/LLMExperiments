# Technological Project — LLM API Benchmark (testry.py)

**Summary:** This repository contains an implementation of a reproducible benchmark for Large Language Models (LLMs) acting as API action generators. The `testry.py` script automates requests to a local or remote OpenAI-compatible LLM, validates the generated JSON against a strict expected structure, and stores the results in CSV format. The project is intended to demonstrate technological soundness, reproducibility, and measurable evaluation results for academic or project defense.

---

## Repository Structure

* `testry.py` — main executable script of the project.
* `README.md` — description of the technological project.
* `llm_bench_results/` — directory containing benchmark results (CSV).
* *(recommended)* `requirements.txt`, `LICENSE`, defense presentation slides.

---

## Installation

### Prerequisites

* Python 3.8 or higher
* An OpenAI-compatible LLM API (local or remote)

### Setup

```bash
# Clone the repository
git clone <repository-url>
cd <project-folder>

# (Optional) Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies (or let the script auto-install)
pip install openai tqdm loguru

# Run project
python testry.py
```

---

## Project Goal

* To demonstrate a **systematic approach to testing LLMs** that generate API instructions in strict JSON format.
* To show that **prompt-only evaluation is insufficient** for scalable and reliable validation.
* To implement automated structural verification of model outputs.

---

## Problem Statement

* LLM outputs are probabilistic and structurally unstable.
* API interfaces require strictly defined formats (HTTP method, endpoint, JSON body).
* Manual inspection or prompt-only testing cannot guarantee correctness across multiple runs.

**Objective:** design and implement a tool that automatically:

1. Sends natural language tasks to an LLM.
2. Receives JSON-formatted responses.
3. Validates their structural correctness.
4. Stores results for quantitative analysis.

---

## Solution Architecture
**Purpose** 

This project builds robust AI agents and an automated testing framework centered on the LLMs.txt standard. It automates the entire pipeline from parsing API descriptors to validating model outputs against structural benchmarks.

**Workflow**

Parsing: Extract endpoints and parameter templates from the LLMs.txt descriptor file.

Generation: Create Natural Language tasks using synonyms and randomized parameters.

Synthesis: Build the "Golden Standard" (Expected JSON) for structural verification.

Execution & Export: Process tasks via API simulation and save validated results to JSONL and CSV for analysis.

**Pipeline:**

`Task Generator → LLM → Structural Validator → CSV Export`

* **Task Generator** — provides natural language instructions.
* **LLM** — generates a sequence of API actions.
* **Validator** — compares the response structure with the expected JSON template.
* **Export** — stores benchmark results in CSV format.

---

## Implementation Details

### Configuration

The benchmark is configured via environment variables:

* `API_BASE` — base URL of an OpenAI-compatible API (default: `http://127.0.0.1:1234/v1`).
* `API_KEY` — API key (default: `lm-studio`).
* `MODEL_NAME` — name of the evaluated model.
* `ITERATIONS` — number of benchmark iterations (default: 250).

### System Prompt

A strict system prompt (`SYSTEM_TASK`) is used to:

* enforce JSON-only output;
* fix the required set and order of keys;
* provide an explicit example of the expected response format.

This significantly reduces output variability and enables deterministic validation.

### Validation Method

The function `json_struct_equal(a, b)` performs structural comparison:

* ignores key order in JSON objects;
* checks the presence of all expected fields;
* allows additional optional fields in the model output;
* recursively validates nested structures.

Thus, the evaluation focuses on **structural correctness rather than byte-level equality**.

---

## Results

For each benchmark iteration, the following data are recorded:

* iteration number;
* task text;
* expected JSON structure;
* model response;
* correctness flag (`correct`);
* response latency (`latency_sec`).

All results are stored in:

```
llm_bench_results/benchmark_results.csv
```

Overall accuracy is computed based on the CSV data.

---

## Reproducibility

The project is fully reproducible:

* execution requires a single command: `python testry.py`;
* supports local LLMs (e.g., via LM Studio);
* dependencies are installed automatically if missing.

---

## Limitations

* The current setup uses a limited number of demonstration tasks.
* Validation is not based on formal JSON Schema (can be extended).
* Semantic correctness of API actions is not evaluated, only structure.

---

## Future Work

* Generation of parameterized and diverse task sets.
* Integration of JSON Schema or OpenAPI-based validation.
* CI/CD integration for regression testing of LLM behavior.
* Extended analytics and visualization of benchmark results.

---

## Compliance with Project Requirements

The project satisfies the stated requirements:

* **Technological project** — a complete, functional benchmarking tool is implemented.
* **Open repository with source code** — all code is publicly available and reproducible.
* **Solution description** — provided in this README in the form of a technological report.
* **Presentation** — can be directly derived from the project structure and results.

---

## Conclusion

This project demonstrates a practical and engineering-oriented approach to benchmarking LLMs in scenarios where strict output structure is critical. The proposed solution can serve as a foundation for more advanced automated validation and evaluation pipelines for language models.
