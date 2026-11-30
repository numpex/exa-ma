-- The query returns three independent breakdowns for the last 30 complete days.
DECLARE end_date DATE DEFAULT DATE_SUB(CURRENT_DATE('Europe/Paris'), INTERVAL 1 DAY);
DECLARE start_date DATE DEFAULT DATE_SUB(end_date, INTERVAL 29 DAY);

WITH events AS (
  SELECT
    DATE_TRUNC(PARSE_DATE('%Y%m%d', event_date), MONTH) AS month,
    event_name,
    CASE event_name
      WHEN 'page_view' THEN (
        SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'page_location'
      )
      WHEN 'deliverable_download_click' THEN (
        SELECT value.string_value FROM UNNEST(event_params) WHERE key = 'link_url'
      )
    END AS url,
    COALESCE(NULLIF(NULLIF(geo.country, ''), '(not set)'), 'Unknown') AS country
  FROM `exa-ma-audience.analytics_566323845.events_*`
  WHERE _TABLE_SUFFIX BETWEEN FORMAT_DATE('%Y%m%d', start_date) AND FORMAT_DATE('%Y%m%d', end_date)
    AND stream_id = '16448765835'
    AND privacy_info.analytics_storage = 'No'
    AND event_name IN ('page_view', 'deliverable_download_click')
),
content_totals AS (
  SELECT
    month,
    IF(event_name = 'page_view', 'page', 'deliverable_click') AS metric,
    REGEXP_REPLACE(url, r'[?#].*$', '') AS label,
    COUNT(*) AS total
  FROM events
  WHERE url IS NOT NULL
  GROUP BY month, metric, label
),
country_totals AS (
  SELECT month, country, COUNT(*) AS views
  FROM events
  WHERE event_name = 'page_view'
  GROUP BY month, country
),
country_report AS (
  SELECT month, 'country' AS metric, IF(views < 10, 'Other', country) AS label, SUM(views) AS total
  FROM country_totals
  GROUP BY month, label
  HAVING SUM(views) >= 10
)
SELECT * FROM content_totals
UNION ALL
SELECT * FROM country_report
ORDER BY month DESC, metric, total DESC, label;
