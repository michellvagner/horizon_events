# %%
import os
import yaml
from pathlib import Path
from processamento_dados import Dados
from compactar_arquivos import zip_arquivos
from datetime import datetime
from sqlalchemy import create_engine
from snowflake.sqlalchemy import URL

# %%
usuario_local = os.getlogin()

BASE_DIR = Path(__file__).resolve().parent

with open(BASE_DIR / 'config.yaml', 'r', encoding='utf-8') as file:
    config = yaml.safe_load(file)

current_email = os.environ['SNOW_USER']

engine = create_engine(URL(
    user=f'{current_email}',
	account=config['loginsnow']['account'],
	warehouse=config['loginsnow']['warehouse'],
	database=config['loginsnow']['database'],
	schema =config['loginsnow']['schema'],
	authenticator=config['loginsnow']['authenticator']
))

# %%
##Instanciando classes
processar_dados = Dados(config['todos_bancos'], config['caminho_rede_db_gt'])
comprimir_arquivos = zip_arquivos(config['caminho_rede_db_gt'], config['caminho_saida'], datetime.now())

data_inicio = config['dt_inicio'].strftime('%Y-%m-%d')
lista_email_destino = config['emails_destino']
lista_email_horizon = config['emails_regras']


# %%

comprimir_arquivos.verificar_caminho_saida()
comprimir_arquivos.verificar_done_files()

# %%

tenants, portfolios = processar_dados.configurar_bancos()
print('[INFO] Configuracoes gerais carregadas!')


# %%
print('[INFO] Verificando os periodos a serem extraídos...')
queries = processar_dados.carregar_queries()

# %%

template_queries = processar_dados.monta_template_query(queries)


# %%

periodo_extracao = processar_dados.periodo_extracao(template_queries, data_inicio, tenants, engine)

# %%
print("[INFO] Verificando arquivos previamente processados...")
lista_faltantes = processar_dados.listar_arquivos(periodo_extracao)


# %%

lista_pastas = processar_dados.listar_pastas()

# %%
print("[INFO] Consultando dados no Snowflake e gerando arquivos .txt...")
processar_dados.processar_arquivos(lista_faltantes, lista_pastas, template_queries, data_inicio, tenants, portfolios, engine)

# %%

print("[INFO] Verificando arquivos previamente enviados e pendentes...")
## COMPACTAR ARQUIVOS
processados_anteriormente = comprimir_arquivos.verificar_arquivos_processados_enviados()


# %%
arquivos_faltantes = comprimir_arquivos.listar_arquivos(processados_anteriormente)

# %%

valida_queries = comprimir_arquivos.carregar_valida_queries()

# %%

template_valida_queries = comprimir_arquivos.montar_template_valida_queries(valida_queries)

# %%

print("[INFO] Consultando quantidades no snowflake...")
valida_relatorio = comprimir_arquivos.validar_relatorio_snowflake(arquivos_faltantes, template_valida_queries, tenants, portfolios, engine)

# %%
print("[INFO] Iniciando separação dos arquivos pendentes para envio...")
comprimir_arquivos.enviar_faltantes(arquivos_faltantes, lista_email_destino, lista_email_horizon, valida_relatorio)

# %%

engine.dispose()
