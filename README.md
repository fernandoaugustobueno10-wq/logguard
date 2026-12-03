
# 🛡️ LogGuard

### Analisador de Logs de Segurança com Python, SQLite e Streamlit

O **LogGuard** é uma aplicação desenvolvida em Python para analisar logs de segurança, detectar comportamentos suspeitos e apresentar alertas em um dashboard interativo.

O projeto foi criado para aplicar conhecimentos de desenvolvimento de software e segurança da informação, incluindo processamento de arquivos, algoritmos, persistência de dados, consultas SQL, testes automatizados e integração contínua.

O LogGuard funciona localmente, sem necessidade de Docker, serviços de nuvem ou servidores externos.

## 📸 Dashboard

![Dashboard do LogGuard](docs/images/dashboard.png)

O dashboard permite visualizar os alertas armazenados, consultar indicadores de segurança, analisar gráficos e importar novos arquivos CSV.

Entre os recursos da interface estão:

- Indicadores de alertas por severidade.
- Contagem de endereços IP distintos.
- Gráficos de distribuição e evolução temporal.
- Filtros por IP, tipo, severidade e período.
- Histórico paginado com 20, 50 ou 100 registros por página.
- Consultas e filtros executados diretamente no SQLite.
- Datas apresentadas em UTC.
- Importação de arquivos CSV pelo navegador.

## 🚀 Funcionalidades

### Análise e detecção

- Leitura de arquivos CSV.
- Validação de colunas obrigatórias.
- Validação de endereços IPv4 e IPv6.
- Validação de datas com fuso horário.
- Normalização de datas para UTC.
- Validação de códigos HTTP.
- Detecção de falhas repetidas de login.
- Detecção de picos de erros HTTP 401, 403 e 404.
- Classificação de alertas por severidade.
- Identificação de episódios distintos por endereço IP.
- Processamento de eventos fora de ordem.

### Persistência

- Armazenamento local em SQLite.
- Prevenção de alertas duplicados.
- Identificação de alertas por hash SHA-256.
- Consultas SQL parametrizadas.
- Transações para operações de gravação.
- Filtros diretamente no banco de dados.
- Paginação utilizando LIMIT e OFFSET.
- Consultas agregadas para indicadores e gráficos.

### Qualidade

- 77 testes automatizados.
- Testes de integração entre CSV, análise e SQLite.
- Testes de entradas inválidas e limites de processamento.
- GitHub Actions para integração contínua.
- Auditoria de dependências com pip-audit.
- Separação de responsabilidades entre os módulos.

## 🛠️ Tecnologias

| Tecnologia | Finalidade |
|---|---|
| Python 3.13 | Linguagem principal |
| Streamlit | Dashboard web |
| SQLite | Persistência de alertas |
| unittest | Testes automatizados |
| pip-audit | Auditoria de dependências |
| Git | Controle de versão |
| GitHub | Repositório de código |
| GitHub Actions | Integração contínua |

O projeto utiliza a biblioteca padrão do Python para a análise dos logs e o SQLite. O Streamlit é a dependência principal da interface web.

## 🏗️ Arquitetura

O LogGuard utiliza uma estrutura modular para separar as responsabilidades da aplicação.

| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Interface de linha de comando |
| `dashboard.py` | Interface Streamlit |
| `logguard/analisador.py` | Validação e detecção de eventos suspeitos |
| `logguard/repositorio.py` | Persistência e paginação SQLite |
| `logguard/consultas_dashboard.py` | Indicadores e consultas agregadas |
| `logguard/painel.py` | Filtros e transformação de dados |
| `tests/` | Testes automatizados |
| `exemplos/` | Arquivos de demonstração |

O dashboard e a interface de terminal reutilizam o mesmo mecanismo de análise e persistência.

## 📁 Estrutura do projeto

```text
logguard/
├── .github/
│   └── workflows/
│       └── tests.yml
├── .streamlit/
│   └── config.toml
├── docs/
│   └── images/
│       └── dashboard.png
├── exemplos/
│   ├── eventos.csv
│   └── eventos_http.csv
├── logguard/
│   ├── __init__.py
│   ├── analisador.py
│   ├── consultas_dashboard.py
│   ├── painel.py
│   └── repositorio.py
├── tests/
│   ├── test_analisador.py
│   ├── test_consultas_dashboard.py
│   ├── test_integracao.py
│   ├── test_paginacao.py
│   ├── test_painel.py
│   ├── test_repositorio.py
│   └── test_seguranca.py
├── .gitignore
├── CHANGELOG.md
├── dashboard.py
├── LICENSE
├── main.py
├── README.md
└── requirements.txt
```

O diretório `dados/`, contendo o SQLite local, e o ambiente virtual `.venv/` não devem ser versionados.

## ⚙️ Instalação

### Pré-requisitos

- Python 3.13.
- Git.
- Navegador atualizado.

### 1. Clonar o repositório

```powershell
git clone https://github.com/fernandoaugustobueno10-wq/logguard.git
cd logguard
```

### 2. Criar o ambiente virtual

```powershell
py -3.13 -m venv .venv
```

### 3. Instalar as dependências

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Não é necessário instalar Docker ou configurar um servidor de banco de dados.

## 🖥️ Executar o dashboard

No diretório principal do projeto:

```powershell
.\.venv\Scripts\python.exe -m streamlit run dashboard.py
```

Abra o endereço:

http://127.0.0.1:8501

O dashboard permite importar arquivos CSV, analisar eventos, visualizar indicadores e consultar o histórico.

Para encerrar o servidor, pressione `Ctrl+C` no terminal.

## 💻 Executar pelo terminal

### Analisar um arquivo sem salvar os alertas

```powershell
.\.venv\Scripts\python.exe main.py exemplos\eventos.csv
```

### Analisar e salvar os alertas

```powershell
.\.venv\Scripts\python.exe main.py exemplos\eventos.csv --salvar
```

### Analisar eventos HTTP

```powershell
.\.venv\Scripts\python.exe main.py exemplos\eventos_http.csv --salvar
```

### Consultar o histórico

```powershell
.\.venv\Scripts\python.exe main.py --historico
```

### Filtrar por severidade

```powershell
.\.venv\Scripts\python.exe main.py --historico --severidade ALTA --limite 10
```

O banco padrão é armazenado em:

```text
dados/logguard.sqlite3
```

O histórico do terminal possui um limite configurável de até 1.000 registros por consulta. O dashboard utiliza paginação independente desse limite.

## 📄 Formato dos arquivos CSV

O LogGuard aceita arquivos CSV com exatamente quatro colunas:

| Coluna | Descrição | Exemplo |
|---|---|---|
| `timestamp` | Data e horário com fuso | `2026-11-22T12:00:00Z` |
| `ip` | Endereço IP | `192.0.2.10` |
| `evento` | Tipo do evento | `login_falha` |
| `status` | Código HTTP | `401` |

Exemplo:

```csv
timestamp,ip,evento,status
2026-11-22T12:00:00Z,192.0.2.10,login_falha,401
2026-11-22T12:01:00Z,192.0.2.10,login_falha,401
2026-11-22T12:02:00Z,192.0.2.10,login_falha,401
2026-11-22T12:03:00Z,192.0.2.10,login_falha,401
2026-11-22T12:04:00Z,192.0.2.10,login_falha,401
```

Os tipos atualmente aceitos são `login_falha`, `login_sucesso` e `requisicao`.

Os endereços IP utilizados nos arquivos de exemplo são reservados para documentação.

## 🔎 Regras de detecção

### Falhas repetidas de login

O LogGuard identifica um episódio suspeito quando um mesmo IP apresenta pelo menos cinco falhas de autenticação, com status HTTP 401 ou 403, em uma janela de dez minutos.

| Duração do episódio | Severidade |
|---|---|
| Até 2 minutos | ALTA |
| Mais de 2 e até 10 minutos | MEDIA |

### Picos de erros HTTP

A aplicação identifica cinco ou mais eventos `requisicao` com o mesmo IP e código HTTP suspeito, dentro de uma janela de cinco minutos.

| Status HTTP | Duração | Severidade |
|---|---|---|
| 401 ou 403 | Até 1 minuto | ALTA |
| 401 ou 403 | Mais de 1 e até 5 minutos | MEDIA |
| 404 | Até 1 minuto | MEDIA |
| 404 | Mais de 1 e até 5 minutos | BAIXA |

Os limites são heurísticos e utilizados para fins demonstrativos. Os eventos são agrupados em episódios não sobrepostos.

Um alerta representa um possível comportamento suspeito, não a confirmação de um ataque.

## 🗄️ Banco de dados e desempenho

O LogGuard utiliza SQLite para manter o histórico entre execuções.

Cada alerta contém informações como tipo, severidade, IP, status HTTP, quantidade de eventos, início, fim e horário de armazenamento.

A persistência utiliza uma chave SHA-256 calculada a partir dos dados do alerta para evitar duplicidades.

O dashboard executa os filtros diretamente no SQLite e utiliza consultas agregadas para calcular os indicadores.

A tabela de histórico utiliza paginação por `LIMIT` e `OFFSET`, evitando carregar todos os registros de uma única vez.

## 🧪 Testes automatizados

A versão 1.0.0 possui **77 testes automatizados**.

| Arquivo | Testes |
|---|---:|
| `test_analisador.py` | 20 |
| `test_repositorio.py` | 10 |
| `test_painel.py` | 9 |
| `test_integracao.py` | 11 |
| `test_seguranca.py` | 10 |
| `test_paginacao.py` | 7 |
| `test_consultas_dashboard.py` | 10 |
| **Total** | **77** |

Para executar a suíte completa:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Resultado esperado:

```text
Ran 77 tests

OK
```

Os testes abrangem validação de CSV, regras de detecção, persistência, duplicidade, filtros, paginação, indicadores e integração.

## 🔄 Integração contínua e auditoria

O GitHub Actions executa verificações a cada push ou pull request para a branch `main`.

O workflow inclui dois jobs:

- `Automated Tests - Python 3.13`: instalação das dependências, verificação de sintaxe, testes automatizados e execução dos exemplos.
- `Dependency Security Audit`: verificação de dependências utilizando pip-audit.

[Consultar GitHub Actions](https://github.com/fernandoaugustobueno10-wq/logguard/actions)

A auditoria verifica vulnerabilidades conhecidas, mas não comprova ausência de todas as falhas de segurança.

## 🔐 Segurança e privacidade

O projeto implementa:

- Validação dos arquivos e dos campos obrigatórios.
- Limite de 5 MB para arquivos CSV.
- Limite de 20.000 eventos por análise.
- Validação de IPs, datas e códigos HTTP.
- Consultas SQL parametrizadas.
- Transações SQLite.
- Tratamento de erros de leitura e persistência.
- Armazenamento temporário dos arquivos importados.
- Execução local da aplicação.
- Exclusão do banco e de arquivos sensíveis do versionamento.

Arquivos de log podem conter informações pessoais. Utilize apenas registros que você tenha autorização para analisar.

Não publique logs reais ou o banco SQLite no GitHub.

## ⚠️ Limitações

O LogGuard é um projeto educacional e de portfólio.

Atualmente:

- Aceita o formato CSV documentado.
- Não importa diretamente logs brutos de Apache, Nginx ou Windows.
- Não realiza monitoramento em tempo real.
- Não possui autenticação nem controle de usuários.
- Foi projetado para execução local.
- Utiliza regras heurísticas que podem gerar falsos positivos.
- Não substitui um SIEM profissional.
- Não possui cobertura completa de testes de interface via navegador.

O dashboard não deve ser exposto diretamente à internet sem controles de segurança adicionais.

## 📌 Evolução

As próximas melhorias poderão incluir suporte a novos formatos de logs, exportação de relatórios, otimizações de desempenho e ampliação dos testes de interface.

O histórico das versões está documentado em [CHANGELOG.md](CHANGELOG.md).

## 📜 Licença

Este projeto é distribuído sob a [Licença MIT](LICENSE).

## 👨‍💻 Autor

**Fernando Augusto Bueno Canquerini**

Estudante de Tecnologia em Análise e Desenvolvimento de Sistemas (TADS) na Universidade Federal do Paraná (UFPR).

Interesses: desenvolvimento de software, Python, backend, bancos de dados e segurança da informação.

**GitHub:** https://github.com/fernandoaugustobueno10-wq

---

LogGuard — Projeto pessoal desenvolvido para aprendizado e portfólio.
