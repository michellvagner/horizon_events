select
    to_varchar(date(created_dttm), 'yyyy-mm-dd') as created_dttm
    from source_horizon.fdw.import
    where date(created_dttm) between '{{data_inicio}}' and dateadd(day, -1, current_date())
    and tenant_cd in {{filtro_tenant}}
    qualify row_number() over ( partition by  date(created_dttm) order by  date(created_dttm) desc  ) = 1