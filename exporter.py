"""Экспорт метрик качества модели для Prometheus.

Метрики берутся из results/metrics_for_prometheus.json — их считает
notebooks/monitoring_demo.ipynb на эталонной и текущей партиях.

Запуск: python exporter.py  (метрики на http://localhost:8000/metrics)
"""

import json
import time
from pathlib import Path

from prometheus_client import Gauge, start_http_server

RESULTS = Path(__file__).parent / "results" / "metrics_for_prometheus.json"
PORT = 8000

model_f1_score = Gauge("model_f1_score", "Macro F1 модели", ["dataset"])
model_f1_bad = Gauge("model_f1_bad", "F1 для класса bad (риск дефолта)", ["dataset"])
model_accuracy = Gauge(
    "model_accuracy", "Accuracy (доля правильных ответов)", ["dataset"]
)
model_roc_auc = Gauge("model_roc_auc", "ROC AUC (площадь под ROC-кривой)", ["dataset"])
model_f1_threshold = Gauge("model_f1_threshold", "Порог macro F1 для алерта ModelF1Low")


def load_metrics():
    with RESULTS.open(encoding="utf-8") as f:
        return json.load(f)


def publish():
    data = load_metrics()
    model_f1_threshold.set(data["threshold"])
    for dataset in ("reference", "current"):
        m = data[dataset]
        model_f1_score.labels(dataset=dataset).set(m["f1_macro"])
        model_f1_bad.labels(dataset=dataset).set(m["f1_bad"])
        model_accuracy.labels(dataset=dataset).set(m["accuracy"])
        model_roc_auc.labels(dataset=dataset).set(m["roc_auc"])


def main():
    start_http_server(PORT)
    print(f"exporter слушает http://localhost:{PORT}/metrics")
    while True:
        # файл перечитывается на каждый цикл: можно обновить метрики без перезапуска
        publish()
        time.sleep(15)


if __name__ == "__main__":
    main()
