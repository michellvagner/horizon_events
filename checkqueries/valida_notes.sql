SELECT 
    'notes_{{filtro_data}}' relatorio,
    count(*) qtd
FROM source_horizon.fdw.notes
WHERE TENANT_CD IN {{filtro_tenant}}
AND CAST (NOTE_DT AS DATE)  = '{{filtro_data}}'
group by all
order by relatorio asc