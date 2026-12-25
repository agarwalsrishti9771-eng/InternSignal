-- name: signal_mix
-- What share of postings falls under each signal?
SELECT signal,
       COUNT(*) AS postings,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS pct
FROM postings
GROUP BY signal
ORDER BY CASE signal WHEN 'Green' THEN 1 WHEN 'Grey' THEN 2 ELSE 3 END;

-- name: signal_by_industry
-- Which industries are most open, and which leave students guessing?
SELECT industry,
       COUNT(*) AS postings,
       SUM(signal = 'Green') AS green,
       SUM(signal = 'Grey')  AS grey,
       SUM(signal = 'Red')   AS red,
       ROUND(100.0 * SUM(signal = 'Green') / COUNT(*), 1) AS green_pct
FROM postings
GROUP BY industry
ORDER BY green_pct DESC, industry;

-- name: reasons
-- What wording is behind each signal?
SELECT signal, label, COUNT(*) AS postings
FROM postings
GROUP BY signal, reason, label
ORDER BY postings DESC, label;

-- name: same_employer_mixed_signals
-- Which employers send different signals in different postings?
SELECT employer,
       COUNT(*) AS postings,
       SUM(signal = 'Green') AS green,
       SUM(signal = 'Grey')  AS grey,
       SUM(signal = 'Red')   AS red
FROM postings
GROUP BY employer
HAVING COUNT(DISTINCT signal) > 1
ORDER BY postings DESC, employer;

-- name: worth_an_email
-- Grey postings that rule out sponsorship but never mention CPT.
-- These are the ones where a short question to the recruiter could help.
SELECT posting_id, employer, title, label
FROM postings
WHERE signal = 'Grey'
  AND reason IN ('no_sponsorship', 'no_future_sponsorship')
ORDER BY employer, title;

-- name: label_check
-- Rule output compared with the expected signal for each posting.
SELECT expected_signal, signal AS rule_signal, COUNT(*) AS postings
FROM postings
WHERE expected_signal <> ''
GROUP BY expected_signal, signal
ORDER BY expected_signal, signal;
