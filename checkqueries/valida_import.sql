SELECT 
    'import_{{filtro_data}}' relatorio,
    count(*) qtd 
    FROM source_horizon.fdw.import
WHERE TENANT_CD IN {{filtro_tenant}}
AND CAST (CREATED_DTTM AS DATE) = '{{filtro_data}}'
and test_xflg = 0
group by all
order by relatorio asc