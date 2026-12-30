SELECT id
FROM policy_lines
WHERE subject = :subject
  AND status = 'Approved'
  AND (item IS NULL OR item = :item)
ORDER BY
  item IS NULL,
  document_date DESC
LIMIT 1;
