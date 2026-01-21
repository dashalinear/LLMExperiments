import sys
import os
import subprocess
import json
import time
from datetime import datetime
from pathlib import Path
from loguru import logger
from tqdm import tqdm
from openai import OpenAI


# =========================
# 0. Ensure dependencies
# =========================
def ensure_packages():
    packages = ["openai", "tqdm", "loguru"]
    for pkg in packages:
        try:
            __import__(pkg)
        except ImportError:
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])


ensure_packages()

# =========================
# 1. CONFIG
# =========================
WORK_DIR = Path("./llm_bench_results")
WORK_DIR.mkdir(exist_ok=True)

API_BASE = os.getenv("API_BASE", "http://127.0.0.1:1234/v1")
API_KEY = os.getenv("API_KEY", "lm-studio")
MODEL_NAME = os.getenv("MODEL_NAME", "mistralai/mistral-nemo-instruct-2407")

ITERATIONS = int(os.getenv("ITERATIONS", "250"))

client = OpenAI(base_url=API_BASE, api_key=API_KEY)

# =========================
# 2. SYSTEM PROMPT (STRICT — шаблон)
# =========================
SYSTEM_TASK = """
You are an API action generator for the Smile platform.

STRICT RULES:
- Output JSON ONLY
- Each action MUST have keys exactly: step, method, endpoint, parameters, body, description
- Include message exactly: "Sequence generated successfully"
- Do NOT add extra keys (like type/module)
- Follow the example exactly, including key order
- No explanations, no markdown

Example Task:
"Create a new data node at position x=100, y=200 with data {'feature': 'value'} in module 1."

Example Response:
{
  "actions": [
    {
      "step": 1,
      "method": "POST",
      "endpoint": "/api/v1/module/1/node_data/",
      "parameters": {},
      "body": {"position": {"x": 100, "y": 200}, "data": {"feature": "value"}},
      "description": "Create a new data node"
    }
  ],
  "message": "Sequence generated successfully"
}
"""

# =========================
# 3. TASKS
# =========================
SAMPLE_TASKS = [
    {
        "id": 1,
        "text": "Create a new data node at position x=100, y=200 with data {'feature': 'value'} in module 1.",
        "expected": {
            "actions": [
                {
                    "step": 1,
                    "method": "POST",
                    "endpoint": "/api/v1/module/1/node_data/",
                    "parameters": {},
                    "body": {
                        "position": {"x": 100, "y": 200},
                        "data": {"feature": "value"},
                    },
                    "description": "Create a new data node",
                }
            ],
            "message": "Sequence generated successfully",
        },
    }
]


# =========================
# 4. REAL MODEL CALL
# =========================
def call_model(task_text: str) -> str | None:
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            temperature=0.0,
            top_p=1.0,
            max_tokens=1024,
            messages=[
                {"role": "system", "content": SYSTEM_TASK},
                {"role": "user", "content": task_text},
            ],
        )
        # Получаем текст ответа модели
        content = getattr(
            getattr(response.choices[0], "message", None), "content", None
        )
        if content is None:
            content = getattr(response.choices[0], "text", None)
        if not content:
            return None
        # Преобразуем в строку и убираем лишние пробелы
        if isinstance(content, (dict, list)):
            return json.dumps(content, ensure_ascii=False)
        return str(content).strip()
    except Exception as e:
        logger.error(f"Model call failed: {e}")
        return None


# =========================
# 5. CSV WRITER
# =========================
def open_csv(path: Path):
    import csv

    try:
        f = open(path, "w", encoding="utf-8", newline="")
    except PermissionError:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = path.with_name(f"{path.stem}_{ts}.csv")
        f = open(path, "w", encoding="utf-8", newline="")

    writer = csv.DictWriter(
        f,
        fieldnames=[
            "iteration",
            "task_id",
            "task_text",
            "expected",
            "llm_response",
            "correct",
            "latency_sec",
        ],
    )
    writer.writeheader()
    return f, writer, path


# =========================
# 6. STRUCTURAL COMPARISON
# =========================
def json_struct_equal(a, b):
    """
    Compare two JSON objects for structural equality:
    - Ignore key order
    - Ignore extra optional fields
    """
    if isinstance(a, dict) and isinstance(b, dict):
        for k in b:  # Only check keys in expected
            if k not in a:
                return False
            if not json_struct_equal(a[k], b[k]):
                return False
        return True
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return False
        return all(json_struct_equal(x, y) for x, y in zip(a, b))
    else:
        return a == b


# =========================
# 7. ITERATION
# =========================
def run_iteration(i: int, task: dict):
    start = time.time()
    expected_obj = task["expected"]
    expected_json = json.dumps(expected_obj, ensure_ascii=False)

    llm_response = call_model(task["text"])
    latency = round(time.time() - start, 2)

    correct = False
    if isinstance(llm_response, str):
        try:
            llm_obj = json.loads(llm_response)
            correct = json_struct_equal(llm_obj, expected_obj)
        except Exception:
            correct = False

    print("\n" + "=" * 80)
    print(f"[{i}/{ITERATIONS}] task_id={task['id']} | correct={correct} | {latency}s")
    print("- MODEL OUTPUT:")
    print(llm_response)
    print("=" * 80)

    return {
        "iteration": i,
        "task_id": task["id"],
        "task_text": task["text"],
        "expected": expected_json,
        "llm_response": llm_response or "",
        "correct": correct,
        "latency_sec": latency,
    }


# =========================
# 8. MAIN
# =========================
def main():
    csv_file, csv_writer, csv_path = open_csv(WORK_DIR / "benchmark_results.csv")

    print(f"\nSTARTING BENCHMARK")
    print(f"MODEL: {MODEL_NAME}")
    print(f"ITERATIONS: {ITERATIONS}\n")

    results = []
    pbar = tqdm(total=ITERATIONS, desc="Benchmark Progress")
    try:
        for i in range(1, ITERATIONS + 1):
            task = SAMPLE_TASKS[(i - 1) % len(SAMPLE_TASKS)]
            row = run_iteration(i, task)
            csv_writer.writerow(row)
            results.append(row)
            pbar.update(1)
    finally:
        pbar.close()
        csv_file.close()

    correct = sum(1 for r in results if r["correct"])
    print(f"\nDONE")
    print(f"Accuracy: {correct}/{len(results)}")
    print(f"CSV saved to: {csv_path}")


if __name__ == "__main__":
    main()
