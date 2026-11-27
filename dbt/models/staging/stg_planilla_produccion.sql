with origen as (
    select *
    from {{ source('crudos', 'planilla_produccion_sintetica') }}
),

limpio as (
    select
        nullif(trim(id_registro), '') as id_registro,
        to_date(nullif(trim(fecha), ''), 'DD/MM/YYYY') as fecha,
        extract(year from to_date(nullif(trim(fecha), ''), 'DD/MM/YYYY'))::int as anio,
        extract(month from to_date(nullif(trim(fecha), ''), 'DD/MM/YYYY'))::int as mes,
        nullif(trim(hora_inicio), '') as hora_inicio,
        nullif(trim(hora_fin), '') as hora_fin,
        nullif(trim(proyecto), '') as proyecto,
        nullif(trim(trabajo_realizado), '') as trabajo_realizado,
        nullif(trim(operario), '') as operario,
        nullif(trim(sector), '') as sector,
        replace(nullif(trim(cantidad_total), ''), ',', '.')::numeric as cantidad_total,
        replace(nullif(trim(cantidad_producida), ''), ',', '.')::numeric as cantidad_producida,
        replace(nullif(trim(cantidad_no_conforme), ''), ',', '.')::numeric as cantidad_no_conforme,
        replace(nullif(trim(minutos_demora), ''), ',', '.')::numeric as minutos_demora,
        nullif(trim(razon_demora), '') as razon_demora,
        nullif(trim(tipo_dia), '') as tipo_dia,
        replace(nullif(trim(horas_trabajadas_decimal), ''), ',', '.')::numeric as horas_trabajadas,
        nullif(trim(hora_extra), '') as hora_extra,
        replace(nullif(trim(tiempo_hora_extra_decimal), ''), ',', '.')::numeric as horas_extra,
        lote_id,
        extraido_en,
        fuente,
        huella
    from origen
)

select *
from limpio
