{% test adds_up(model, column_name, to) %}
SELECT ours.total AS ours, theirs.total AS theirs
FROM (SELECT sum({{ column_name }}) AS total FROM {{ model }}) AS ours,
     ({{ to }}) AS theirs
WHERE ours.total IS DISTINCT FROM theirs.total
{% endtest %}
