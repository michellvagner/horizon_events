select
    'actions_{{filtro_data}}' relatorio,
    count(*) qtd
    from source_horizon.fdw.actions as a
WHERE A.TENANT_CD IN {{filtro_tenant}}
and cast(ACT_CRE_DT as date) = '{{filtro_data}}'
group by all
order by relatorio asc
