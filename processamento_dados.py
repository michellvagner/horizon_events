import os
import pandas as pd
from pathlib import Path
from jinja2 import Template
from datetime import datetime
class Dados:
    def __init__(self, banco, caminho):
        self.bancos = banco
        self.caminho = Path(caminho)
        self.templates = {}
        self.base_dir = Path(__file__).resolve().parent

    def configurar_bancos(self):
        tenants = list(self.bancos.keys())
        portfolios = []

        for client_xid in self.bancos.values():
            for bancos in client_xid.values():
                portfolios.extend(bancos)

        return tuple(tenants), tuple(portfolios)

    def carregar_queries(self):
        with open(f"{self.base_dir}/queries/datas.sql", "r", encoding="utf-8") as arquivo_periodo_datas, \
                open(f"{self.base_dir}/queries/import.sql", "r", encoding="utf-8") as arquivo_import, \
                open(f"{self.base_dir}/queries/case.sql", "r", encoding="utf-8") as arquivo_case, \
                open(f"{self.base_dir}/queries/status.sql", "r", encoding="utf-8") as arquivo_status, \
                open(f"{self.base_dir}/queries/actions.sql", "r", encoding="utf-8") as arquivo_actions, \
                open(f"{self.base_dir}/queries/notes.sql", "r", encoding="utf-8") as arquivo_notes:

            return {
                "query_datas" : arquivo_periodo_datas.read(),
                "query_import": arquivo_import.read(),
                "query_case": arquivo_case.read(),
                "query_status": arquivo_status.read(),
                "query_actions": arquivo_actions.read(),
                "query_notes": arquivo_notes.read()
            }
        
    def monta_template_query(self, queries):
        return{
        "template_query_datas": Template(queries["query_datas"]),
        "template_query_import": Template(queries["query_import"]),
        "template_query_case": Template(queries["query_case"]),
        "template_query_status": Template(queries["query_status"]),
        "template_query_actions": Template(queries["query_actions"]),
        "template_query_notes": Template(queries["query_notes"])
        }
    
    def periodo_extracao(self, templates, data_inicio, tenants, engine):
        query_render_datas = templates['template_query_datas'].render(
            data_inicio=data_inicio,
            filtro_tenant=tenants
        )
        
        periodo = pd.read_sql(query_render_datas, engine)
        periodo = periodo.iloc[:, 0].to_list()

        data_snow = []
        for data in periodo:
            data_snow.append(data)
        data_snow.sort()

        return data_snow

    def listar_arquivos(self, data_snow):

        lista_pastas = [pasta for pasta in self.caminho.iterdir() if pasta.is_dir()]
        lista_arquivos_processados = []

        for pasta in lista_pastas:
            nome_pasta = pasta.name
            padrao = f'{nome_pasta.lower()}_*.txt'
            lista_arquivos = list(pasta.glob(padrao))

            for arquivo in lista_arquivos:
                dt_arquivo = os.path.splitext(os.path.basename(arquivo))[0].split("_")[2]
                lista_arquivos_processados.append(dt_arquivo)

        lista_arquivos_processados.sort()
			
        lista_faltantes = [arquivo_faltante for arquivo_faltante in data_snow if arquivo_faltante not in lista_arquivos_processados]

        return lista_faltantes if lista_faltantes else []
    
    def listar_pastas(self):
        return [pasta for pasta in self.caminho.iterdir() if pasta.is_dir()]
    
    def processar_arquivos(self, lista_faltantes, lista_pastas, template_queries, data, tenants, portfolios, engine):
        if len(lista_faltantes) != 0:
            print(f'[INFO] Processando relatórios para as datas: {lista_faltantes}')
            queries_renderizadas = {}
            for data in lista_faltantes:
			
                queries_renderizadas['template_query_import'] = template_queries['template_query_import'].render(filtro_tenant=tenants, filtro_data=data)
                queries_renderizadas['template_query_case'] = template_queries['template_query_case'].render(filtro_crd_port=portfolios , filtro_data=data)

                queries_renderizadas['template_query_status'] = template_queries['template_query_status'].render(filtro_tenant=tenants , filtro_data=data)
                queries_renderizadas['template_query_actions'] = template_queries['template_query_actions'].render(filtro_tenant=tenants , filtro_data=data)
                queries_renderizadas['template_query_notes'] = template_queries['template_query_notes'].render(filtro_tenant=tenants , filtro_data=data)

                for pasta in lista_pastas:
                    nome_pasta = pasta.name
                    if nome_pasta == 'import':
                        df = pd.read_sql(queries_renderizadas['template_query_import'], engine)
                        df.to_csv(
                            fr'{self.caminho}\{nome_pasta}\{nome_pasta.lower()}_{data}_{datetime.now().strftime("%Y%m%d%H%M%S%f")[:-3]}.txt',
                            sep=',',
                            index=False
                            )
                        del df
                        print(f'[INFO] Feito {nome_pasta}:: {data}')

                    elif nome_pasta == 'case':
                        df = pd.read_sql(queries_renderizadas['template_query_case'], engine)
                        df.to_csv(
                            fr'{self.caminho}\{nome_pasta}\{nome_pasta.lower()}_{data}_{datetime.now().strftime('%Y%m%d%H%M%S%f')[:-3]}.txt',
                            sep=',', 
                            index=False
                            )
                        del df
                        print(f'[INFO] Feito {nome_pasta}:: {data}')

                    elif nome_pasta == 'status':
                        df = pd.read_sql(queries_renderizadas['template_query_status'], engine)
                        df.to_csv(
                            fr'{self.caminho}\{nome_pasta}\{nome_pasta.lower()}_{data}_{datetime.now().strftime('%Y%m%d%H%M%S%f')[:-3]}.txt',
                            sep=',',
                            index=False
                            )
                        del df
                        print(f'[INFO] Feito {nome_pasta}:: {data}')

                    elif nome_pasta == 'notes':
                        df = pd.read_sql(queries_renderizadas['template_query_notes'], engine)
                        df.to_csv(
                            fr'{self.caminho}\{nome_pasta}\{nome_pasta.lower()}_{data}_{datetime.now().strftime('%Y%m%d%H%M%S%f')[:-3]}.txt',
                            sep=',',
                            index=False
                            )
                        del df
                        print(f'[INFO] Feito {nome_pasta}:: {data}')

                    elif nome_pasta == 'actions':
                        df = pd.read_sql(queries_renderizadas['template_query_actions'], engine)
                        df.to_csv(
                            fr'{self.caminho}\{nome_pasta}\{nome_pasta.lower()}_{data}_{datetime.now().strftime('%Y%m%d%H%M%S%f')[:-3]}.txt',
                                sep=',',
                                index=False
                                )
                        del df
                        print(f'[INFO] Feito {nome_pasta}:: {data}')
        else:
            print('[INFO] Nenhum arquivo precisa ser processado hoje!')    
