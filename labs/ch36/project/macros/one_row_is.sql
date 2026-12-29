{# What is one row? A table must have rows, no key twice, and no blank in a key. #}
{% test one_row_is(model, columns) %}
SELECT 'twice or blank' AS fault, {{ columns | join(', ') }}
FROM {{ model }}
GROUP BY ALL
HAVING count(*) > 1 {% for column in columns %} OR {{ column }} IS NULL {% endfor %}
UNION ALL
SELECT 'it is empty' {% for column in columns %}, NULL {% endfor %}
WHERE NOT EXISTS (FROM {{ model }})
{% endtest %}
