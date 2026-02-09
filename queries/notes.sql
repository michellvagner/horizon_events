SELECT * FROM source_horizon.fdw.notes
WHERE TENANT_CD IN {{filtro_tenant}}
AND CAST (NOTE_DT AS DATE) = '{{filtro_data}}'