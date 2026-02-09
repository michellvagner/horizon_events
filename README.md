# HORIZON_EVENTS

## 🧠 Sobre o projeto

Pipeline com informações ficticias simulando uma requisição de dados de uma empresa:
import, case, note, actions, status

Para cumprir essa demanda, esse pipeline consulta o snowflake e cria uma lista de datas desde o dia que pode ser configurado pelo usuario através do config.yaml.
Após a consulta o resultado é comparado com as datas dos arquivos que estão na rede e os arquivos que não estiverem na rede on-premisses são consultados no snowflake relatório por relatório até a data atual -1, para evitar que seja gerado relatório do dia atual.

Após o processo de extração ser executado, o pipeline acessa cada quantidade extraída do snowflake e faz a contagem dos arquivos de texto exportados e registra no arquivo html que será anexado posteriormente ao email final, o script passa os valores através do template jinja no tmp_relatórios.html e salva o resultado como relatórios.html que está incluso CSS.
Deixei o script todo em um arquivo porque o pipeline anexa o html no email, assim a pessoa consegue visualizar com um unico arquivo.

Ao final da execução o pipeline informa que devemos enviar os emails para os destinatarios, o envio não ocorre via outlook e sim por uma plataforma externa.

## 🧩 Tecnologias

Pyyaml
Jinja
Pandas
Snowflake
HTML
CSS

## ❗ Pré- requisitos e instalação

Para utilizar a ferramenta seguir os passos abaixo:

Python 3.10+
Pipenv instalado (python -m pipenv install)
Acesso a rede interna
Configurar as seguintes variaveis de ambiente para conta: 
    SNOW_ACCT: horizon.us-east-1
    SNOW_USER: seu email
Rodar na pasta do ambiente "python -m pipenv sync" para instalar as libs desse projeto
Executar o run.bat