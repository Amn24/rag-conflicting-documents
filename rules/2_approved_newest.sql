SELECT id
FROM policy_lines
WHERE subject = :subject
  AND status = 'Approved'
ORDER BY document_date DESC
LIMIT 1;
