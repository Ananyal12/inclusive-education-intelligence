-- Run after the application has created the inclusion_v1_* tables.
-- Positive gaps indicate higher attendance without reported difficulties.
SELECT country, survey_year, level,
       MAX(CASE WHEN status = 'With difficulties' THEN percent END) AS with_pct,
       MAX(CASE WHEN status = 'Without difficulties' THEN percent END) AS without_pct,
       MAX(CASE WHEN status = 'Without difficulties' THEN percent END)
       - MAX(CASE WHEN status = 'With difficulties' THEN percent END) AS gap_pp
FROM inclusion_v1_attendance
GROUP BY country, survey_year, level
ORDER BY level, gap_pp DESC;

-- Equal-country averages, not population-weighted regional estimates.
SELECT level, status, AVG(percent) AS mean_percent
FROM inclusion_v1_attendance
GROUP BY level, status
ORDER BY level, status;

SELECT country, age, domain, percent
FROM inclusion_v1_functioning
WHERE age = '5-17' AND domain IN ('Learning', 'Communicating')
ORDER BY country, domain;
