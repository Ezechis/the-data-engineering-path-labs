{# A column of this table adds up to the same as a question to another one. #}
{% test adds_up(model, column, to) %}
SELECT ours.total AS ours, theirs.total AS theirs
FROM (SELECT sum({{ column }}) AS total FROM {{ model }}) AS ours, ({{ to }}) AS theirs
WHERE ours.total IS DISTINCT FROM theirs.total
{% endtest %}
