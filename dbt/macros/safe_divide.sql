{% macro safe_divide(numerator, denominator, default=None) %}
    case when {{ denominator }} is null or {{ denominator }} = 0 then {{ default if default is not none else 'null' }} else ({{ numerator }})::numeric / ({{ denominator }}) end
{% endmacro %}
