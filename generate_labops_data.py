import uuid
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
from faker import Faker
from sqlalchemy import text

from db import engine

fake = Faker()

# -------------------------------
# Config
# -------------------------------
NUM_ORDERS = 500
MODEL_VERSION = "risk-model-v1.0"

TEST_TYPES = ["CBC", "BMP", "LFT", "CRP", "D_DIMER"]
PRIORITIES = ["STAT", "URGENT", "ROUTINE"]
SHIFTS = ["DAY", "EVENING", "NIGHT"]
LOCATIONS = ["ER", "ICU", "OPD", "WARD"]

# -------------------------------
# Helper functions
# -------------------------------
def random_ts(start: datetime, min_offset=5, max_offset=60):
    return start + timedelta(minutes=random.randint(min_offset, max_offset))


# -------------------------------
# 1️⃣ lab_orders
# -------------------------------
lab_orders = []

for _ in range(NUM_ORDERS):
    order_id = str(uuid.uuid4())
    base_ts = fake.date_time_between(start_date="-7d", end_date="now")

    collected = random_ts(base_ts)
    received = random_ts(collected)
    analyzer = random_ts(received)
    verified = random_ts(analyzer)
    available = random_ts(verified)

    lab_orders.append({
        "order_id": order_id,
        "patient_id": f"P-{uuid.uuid4().hex[:10]}",
        "encounter_id": f"E-{uuid.uuid4().hex[:8]}",
        "test_type": random.choice(TEST_TYPES),
        "priority": random.choice(PRIORITIES),
        "ordering_location": random.choice(LOCATIONS),
        "order_placed_ts": base_ts,
        "specimen_collected_ts": collected,
        "specimen_received_ts": received,
        "analyzer_start_ts": analyzer,
        "result_verified_ts": verified,
        "result_available_ts": available,
        "shift_code": random.choice(SHIFTS)
    })

df_orders = pd.DataFrame(lab_orders)

df_orders.to_sql(
    "lab_orders",
    engine,
    schema="lab_intelligence",
    if_exists="append",
    index=False
)

print("Inserted lab_orders")

# -------------------------------
# 2️⃣ tat_thresholds
# -------------------------------
tat_rows = []

for test in TEST_TYPES:
    for priority in PRIORITIES:
        for shift in SHIFTS:
            tat_rows.append({
                "test_type": test,
                "priority": priority,
                "shift_code": shift,
                "p85_tat_minutes": random.randint(45, 180),
                "sample_size": random.randint(50, 500),
                "computed_on": datetime.utcnow().date()
            })

df_tat = pd.DataFrame(tat_rows)

df_tat.to_sql(
    "tat_thresholds",
    engine,
    schema="lab_intelligence",
    if_exists="append",
    index=False
)

print("Inserted tat_thresholds")

# -------------------------------
# 3️⃣ order_segments
# -------------------------------
segments = []

for _, row in df_orders.iterrows():
    pre = (row.specimen_collected_ts - row.order_placed_ts).total_seconds() / 60
    intra = (row.analyzer_start_ts - row.specimen_received_ts).total_seconds() / 60
    post = (row.result_available_ts - row.result_verified_ts).total_seconds() / 60
    total = pre + intra + post

    segments.append({
        "order_id": row.order_id,
        "segment_pre_analytic_min": round(pre, 2),
        "segment_intra_lab_min": round(intra, 2),
        "segment_post_analytic_min": round(post, 2),
        "total_tat_minutes": round(total, 2)
    })

df_segments = pd.DataFrame(segments)

df_segments.to_sql(
    "order_segments",
    engine,
    schema="lab_intelligence",
    if_exists="append",
    index=False
)

print("Inserted order_segments")

# -------------------------------
# 4️⃣ risk_inference_logs
# -------------------------------
risk_logs = []

for _, row in df_segments.iterrows():
    threshold = random.randint(60, 120)
    predicted = row.total_tat_minutes + random.uniform(-10, 30)
    risk_score = min(max(predicted / threshold, 0), 1)

    risk_logs.append({
        "order_id": row.order_id,
        "delay_threshold_minutes": threshold,
        "predicted_tat_minutes": round(predicted, 2),
        "delay_risk_score": round(risk_score, 2),
        "risk_band": (
            "HIGH" if risk_score > 0.8
            else "MEDIUM" if risk_score > 0.5
            else "LOW"
        ),
        "primary_segment_flag": random.choice(
            ["PRE_ANALYTIC", "INTRA_LAB", "POST_ANALYTIC"]
        ),
        "explanation_template_ids": ["SEG_DELAY", "SHIFT_LOAD"],
        "model_version": MODEL_VERSION,
        "inference_ts": datetime.utcnow()
    })

df_risk = pd.DataFrame(risk_logs)

df_risk.to_sql(
    "risk_inference_logs",
    engine,
    schema="lab_intelligence",
    if_exists="append",
    index=False
)

print("Inserted risk_inference_logs")

print("✅ Synthetic LabOps Insight data generation complete")