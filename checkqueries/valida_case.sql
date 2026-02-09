SELECT 
    'case_{{filtro_data}}' relatorio,
    count(*) qtd
FROM source_horizon.fdw.case
WHERE CRD_PORT IN {{filtro_crd_port}}
AND CAST(CAS_CRE_DT AS DATE)  = '{{filtro_data}}'
group by all
order by relatorio asc