import win32com.client as win32
import pandas as pd
from jinja2 import Template
import os
import secrets
import string
import shutil
from pathlib import Path
from datetime import datetime
class zip_arquivos:
    def __init__(self, caminho, saida, data):
        self.caminho = Path(caminho)
        self.saida = Path(saida)
        self.data = data.strftime('%Y-%m-%d')
        self.base_dir = Path(__file__).resolve().parent

    def verificar_caminho_saida(self):
        if not self.saida.exists():
            self.saida.mkdir()
    
    def verificar_done_files(self):

        arquivo_done_file = Path(f'{self.base_dir}/done_file.txt')
        if not arquivo_done_file.exists():
            arquivo_done_file.touch()
        
    def verificar_arquivos_processados_enviados(self):
        ##VERIFICAR ARQUIVOS JA PROCESSADOS E ENVIADOS
        with open(f'{self.base_dir}/done_file.txt', 'r') as done_file:
            linhas_file = done_file.readlines()

        processados_anteriormente = []
        if len(linhas_file) > 0:
            ##PERCORRE O DONE
            for linha in linhas_file:
                arquivo_processado = linha.strip().split("\t")[0]
                processados_anteriormente.append(arquivo_processado)

        return processados_anteriormente
    
    def listar_arquivos(self, processados_anteriormente):
        ## LISTA OS ARQUIVOS NA PASTA ORIGINAL
        pastas = [pasta for pasta in self.caminho.iterdir() if pasta.is_dir()]
        pastas

        lista_arquivos = []
        for pasta in pastas:
            nome_pasta = pasta.name.lower()
            arquivos = list(pasta.glob(f'{nome_pasta}*.txt'))

            for arquivo in arquivos:
                arquivo_nome = os.path.basename(arquivo.__str__()).split(".")[0].rsplit("_", 1)[0]

                lista_arquivos.append(arquivo_nome)

        ## COMPARA OS ARQUIVOS DA PASTA COM OS PROCESSADOS E MANTEM O QUE NAO FOI FEITO
        arquivos_faltantes = [arquivo for arquivo in lista_arquivos if arquivo not in processados_anteriormente]

        print(f'[INFO] {'Existem arquivos' if len(arquivos_faltantes) > 0 else 'Nenhum arquivo'} para processar')
        
        return arquivos_faltantes
    
    def gerar_senha(self):
        tamanho = 16
        caracteres = string.ascii_letters + string.digits + "@&$=#!"
        return ''.join(secrets.choice(caracteres) for _ in range(tamanho))

    
    def carregar_valida_queries(self):
        with open(f"{self.base_dir}/checkqueries/valida_import.sql", "r", encoding="utf-8") as arquivo_valida_import, \
            open(f"{self.base_dir}/checkqueries/valida_case.sql", "r", encoding="utf-8") as arquivo_valida_case, \
            open(f"{self.base_dir}/checkqueries/valida_status.sql", "r", encoding="utf-8") as arquivo_valida_status, \
            open(f"{self.base_dir}/checkqueries/valida_notes.sql", "r", encoding="utf-8") as arquivo_valida_notes, \
            open(f"{self.base_dir}/checkqueries/valida_actions.sql", "r", encoding="utf-8") as arquivo_valida_actions:

            return {
                "query_valida_import": arquivo_valida_import.read(),
                "query_valida_case": arquivo_valida_case.read(),
                "query_valida_status": arquivo_valida_status.read(),
                "query_valida_notes": arquivo_valida_notes.read(),
                "query_valida_actions": arquivo_valida_actions.read()
            }
        
    def montar_template_valida_queries(self, valida_queries):
        return{
            "template_valida_query_import": Template(valida_queries["query_valida_import"]),
            "template_valida_query_case": Template(valida_queries["query_valida_case"]),
            "template_valida_query_status": Template(valida_queries["query_valida_status"]),
            "template_valida_query_notes": Template(valida_queries["query_valida_notes"]),
            "template_valida_query_actions": Template(valida_queries["query_valida_actions"])
        }

    def validar_relatorio_snowflake(self, arquivos_faltantes, template_valida_queries, tenants, portfolios, engine):
        valida_relatorio = {}
        for arquivo in arquivos_faltantes:
            data_faltantes = arquivo.rsplit("_", 1)[1]

            query_render_valida_import = template_valida_queries["template_valida_query_import"].render(filtro_tenant=tenants, filtro_data=data_faltantes)
            query_render_valida_case = template_valida_queries["template_valida_query_case"].render(filtro_crd_port=portfolios , filtro_data=data_faltantes)

            query_render_valida_status = template_valida_queries["template_valida_query_status"].render(filtro_tenant=tenants , filtro_data=data_faltantes)
            query_render_valida_notes = template_valida_queries["template_valida_query_notes"].render(filtro_tenant=tenants , filtro_data=data_faltantes)
            query_render_valida_actions = template_valida_queries["template_valida_query_actions"].render(filtro_tenant=tenants , filtro_data=data_faltantes)

            dfs_relatorio = [
                pd.read_sql(query_render_valida_import, engine),
                pd.read_sql(query_render_valida_case, engine),
                pd.read_sql(query_render_valida_status, engine),
                pd.read_sql(query_render_valida_notes, engine),
                pd.read_sql(query_render_valida_actions, engine),
            ]

            for df in dfs_relatorio:
                dict_relatorio = dict(zip(df['relatorio'], df['qtd']))

                for relatorio, qtd in dict_relatorio.items():
                    valida_relatorio[relatorio] = qtd

        valida_relatorio = dict(sorted(valida_relatorio.items()))
        return valida_relatorio

    
    def gera_tabela_html(self, tabelaEmail, valida_relatorio):
        
        html = ''
        for relatorio, qtd in tabelaEmail.items():
            relatorio_normalizado = relatorio.rsplit("_", 1)[0]
            qtd_snow = valida_relatorio.get(relatorio_normalizado, 0)
            qtd = f"{qtd:,}".replace(",", ".")
            qtd_snow = f"{qtd_snow:,}".replace(",", ".")
            html += f"""<tr>
            <td class="nome-relatorio">{relatorio}</td>
            <td class="numeric-cell">{qtd}</td>
            <td class="numeric-cell">{qtd_snow}</td>
            <td>{'<span class="status-ok status-badge">OK' if qtd == qtd_snow else '<span class="status-error status-badge">ERRO'}</span></td>
        </tr>
            """

        with open(f"{self.base_dir}/tmp/tmp_relatorios.html", "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()
            
        template_conteudo = Template(conteudo)
        conteudo_renderizado = template_conteudo.render(tabela_str=html)

        with open(f"{self.base_dir}/relatorios.html", "w", encoding="utf-8") as arquivo:
            arquivo.write(conteudo_renderizado)

        print("[INFO] Tabela HTML criada com sucesso. Preparando para anexar ao e-mail...")

    
    def enviar_email(self, subject_text, body_text, lista_email_destino, lista_email_horizon ):
        
        hora = datetime.now().hour
        if hora < 12:
            greeting = 'bom dia'
        elif hora < 18:
            greeting = 'boa tarde'
        else:
            greeting = 'boa noite'

        outlook = win32.Dispatch('outlook.application')
        email = outlook.CreateItem(0)
        email.To = lista_email_destino
        email.CC = lista_email_horizon
        email.Attachments.Add(os.path.abspath(f"{self.base_dir}/relatorios.html"))
        email.Subject = f"{subject_text}"
        email.HTMLBody = f"""
        <p>Prezados {greeting}!</p>
        <p>{body_text}</p>
        """

        email.Send()

        return
    
    def enviar_faltantes(self, arquivos_faltantes, lista_email_destino, lista_email_horizon, valida_relatorio):
        if len(arquivos_faltantes) > 0:
            pasta_destino = self.saida / f'callink_request_{datetime.now().strftime('%Y%m%d%H%M%S%f')[:-3]}'
            os.makedirs(pasta_destino)
            
            tabelaEmail = {}
            for arquivo_ausente in arquivos_faltantes:
                nome_arquivo = arquivo_ausente.rsplit("_", 1)[0].upper()
                pasta = self.caminho / nome_arquivo
                padrao = f"{arquivo_ausente}*.txt"
                arquivos_encontrados = list(pasta.glob(padrao))

                for cada_arquivo_encontrado in arquivos_encontrados:

                    arquivo_name = os.path.basename(cada_arquivo_encontrado).split(".")[0]
                    qtd_linhas = len(pd.read_csv(cada_arquivo_encontrado))
                    tabelaEmail[arquivo_name] = qtd_linhas

                    shutil.copy2(cada_arquivo_encontrado, pasta_destino)

                    with open(f'{self.base_dir}/done_file.txt', 'a') as done_file:
                        done_file.write(f"{arquivo_ausente}\n")

            tabelaEmail = dict(sorted(tabelaEmail.items()))

            if len(arquivos_faltantes) > 10:
                msg = 'em alguns instantes estarão disponibilizados'
            else:
                msg = 'enviados'
      
            subject_text = f'{self.data}:: RELATÓRIOS HORIZON'
            body_text = f"""Foram processados {len(arquivos_faltantes)} novos arquivos e {msg} via EMAIL no dia {self.data}.
                        Segue, em anexo, os detalhes quantitativos."""
            
            self.gera_tabela_html(tabelaEmail, valida_relatorio)

            self.enviar_email(subject_text, body_text, lista_email_destino, lista_email_horizon)

            print(f'Os arquivos foram processados em: {pasta_destino}')
            print('=' * 70)
            print(f'\nEnvie o email via EMAIL com prazo de expiração dos arquivos em 10 dias e com Classification Secrets')
            print(f'com os arquivos da pasta {pasta_destino} para os seguintes destinatarios :')
            print(f'{lista_email_destino}')
            print('Com copia para:')
            print(f'{lista_email_horizon}')
            print('Com o seguinte conteudo:')
            print(f'Subject:: {self.data}:: RELATÓRIOS HORIZON')
            print(f"Body::")
            print("=" * 70)
            print(f"Prezados, {'bom dia' if datetime.now().hour < 12 else 'boa tarde' if datetime.now().hour < 18 else 'boa noite'}!")
            print(f"Foram processados {len(arquivos_faltantes)} novos arquivos e enviados dia {self.data}.")
        else:
            print('[INFO] Nenhum arquivo novo para processar!')