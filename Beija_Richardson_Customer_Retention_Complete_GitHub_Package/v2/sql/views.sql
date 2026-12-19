DROP VIEW IF EXISTS segment_summary;
CREATE VIEW segment_summary AS
SELECT card_category, risk_band, COUNT(*) AS customer_count,
       SUM(actual_churn) AS observed_churners,
       AVG(actual_churn) AS observed_churn_rate,
       AVG(risk_probability) AS mean_model_score
FROM heldout_scores GROUP BY card_category, risk_band;
DROP VIEW IF EXISTS outreach_queue;
CREATE VIEW outreach_queue AS
SELECT customer_key, card_category, risk_probability, priority_rank,
       transaction_count, months_inactive
FROM heldout_scores ORDER BY priority_rank;
