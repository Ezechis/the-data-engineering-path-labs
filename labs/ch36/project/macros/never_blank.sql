{# These columns have something in every row. #}
{% test never_blank(model, columns) %}
FROM {{ model }}
WHERE {% for column in columns %} {{ column }} IS NULL {% if not loop.last %} OR {% endif %} {% endfor %}
{% endtest %}
