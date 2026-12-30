SELECT id
FROM policy_lines
WHERE subject = :subject
ORDER BY document_date DESC
LIMIT 1;
