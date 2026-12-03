
# Changelog

Histórico de alterações relevantes do LogGuard.

## [1.0.0] - 2026-12-03

Primeira versão estável para execução local, demonstração e portfólio.

### Funcionalidades

- Análise de logs de segurança em formato CSV.
- Detecção de falhas repetidas de autenticação.
- Detecção de picos de erros HTTP 401, 403 e 404.
- Classificação de alertas por severidade.
- Armazenamento persistente em SQLite.
- Controle de duplicidade de alertas.
- Dashboard interativo com Streamlit.
- Gráficos de severidade e evolução temporal.
- Filtros por IP, tipo de alerta, severidade e período.
- Paginação de resultados no histórico.
- Consultas agregadas para indicadores do dashboard.
- Interface de linha de comando.

### Qualidade e segurança

- 77 testes automatizados.
- Testes de integração entre CSV, detecção e SQLite.
- Testes de validação e entradas inválidas.
- Consultas SQL parametrizadas.
- Verificação de limites de processamento.
- Integração contínua com GitHub Actions.
- Auditoria de dependências com pip-audit.
- Documentação de instalação, execução e limitações.

### Limitações conhecidas

- Uso local, sem autenticação de usuários.
- Sem monitoramento em tempo real.
- Suporte limitado ao formato CSV documentado.
- Regras heurísticas sujeitas a falsos positivos.
- Não substitui um sistema SIEM profissional.
