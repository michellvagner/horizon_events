select * from source_horizon.fdw.status
WHERE TENANT_CD IN {{filtro_tenant}}
AND cast(STATUS_DT as date) = '{{filtro_data}}'