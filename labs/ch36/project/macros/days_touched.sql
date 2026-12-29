{# The days that this evening has touched. src/night.py writes them down, and night.sh takes the list away again. #}
{% macro days_touched() %}(SELECT day FROM {{ source('brokerage', 'days_touched') }}){% endmacro %}
