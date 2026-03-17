TAT_DISTRIBUTION = """
SELECT total_tat_minutes
FROM lab_intelligence.order_segments
"""

AVG_TAT_BY_TEST = """
SELECT
l.test_type,
ROUND(AVG(s.total_tat_minutes),1) AS avg_tat
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
GROUP BY l.test_type
ORDER BY avg_tat DESC
"""

SHIFT_PERFORMANCE = """
SELECT
l.shift_code,
ROUND(AVG(s.total_tat_minutes),1) AS avg_tat
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
GROUP BY l.shift_code
"""

RISK_DISTRIBUTION = """
SELECT
risk_band,
COUNT(*) AS orders
FROM lab_intelligence.risk_inference_logs
GROUP BY risk_band
"""

TOTAL_ORDERS = """
SELECT COUNT(*) AS total_orders
FROM lab_intelligence.lab_orders
"""

AVG_TAT = """
SELECT ROUND(AVG(total_tat_minutes),1) AS avg_tat
FROM lab_intelligence.order_segments
"""

SLA_BREACH = """
SELECT
ROUND(
COUNT(*) FILTER (
    WHERE s.total_tat_minutes > t.p85_tat_minutes
) * 100.0 / COUNT(*),1
) AS breach_percentage
FROM lab_intelligence.lab_orders l
JOIN lab_intelligence.order_segments s
ON l.order_id = s.order_id
JOIN lab_intelligence.tat_thresholds t
ON l.test_type = t.test_type
AND l.priority = t.priority
AND l.shift_code = t.shift_code
"""

HIGH_RISK_ORDERS = """
SELECT COUNT(*) AS high_risk
FROM lab_intelligence.risk_inference_logs
WHERE risk_band = 'HIGH'
"""

