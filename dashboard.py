
import tempfile
from datetime import date, datetime, timezone
from pathlib import Path

import streamlit as st

from logguard.analisador import (
    ArquivoInvalido,
    detectar_falhas,
    detectar_picos_http,
    ler_eventos,
)
from logguard.consultas_dashboard import (
    RepositorioDashboard,
    ResumoDashboard,
)
from logguard.painel import dados_tabela
from logguard.repositorio import (
    ErroRepositorio,
    PaginaAlertas,
    RepositorioAlertas,
)


BANCO = Path(__file__).resolve().parent / (
    "dados/logguard.sqlite3"
)

MAX_BYTES = 5 * 1024 * 1024


def analisar_upload(arquivo) -> tuple[int, int, int]:
    conteudo = arquivo.getvalue()

    if not conteudo:
        raise ArquivoInvalido(
            "O arquivo CSV está vazio."
        )

    if len(conteudo) > MAX_BYTES:
        raise ArquivoInvalido(
            "O arquivo ultrapassa 5 MB."
        )

    with tempfile.TemporaryDirectory(
        prefix="logguard_"
    ) as diretorio:
        caminho = Path(diretorio) / "entrada.csv"
        caminho.write_bytes(conteudo)
        eventos = ler_eventos(caminho)

    alertas = (
        detectar_falhas(eventos)
        + detectar_picos_http(eventos)
    )

    repositorio = RepositorioAlertas(BANCO)
    inseridos = repositorio.salvar(alertas)

    return (
        len(eventos),
        len(alertas),
        inseridos,
    )


def exibir_importacao() -> None:
    st.subheader("Analisar arquivo CSV")

    st.caption(
        "Importe um arquivo no formato "
        "timestamp,ip,evento,status. "
        "Limite de 5 MB."
    )

    with st.form("formulario_importacao"):
        arquivo = st.file_uploader(
            "Selecione um arquivo CSV",
            type=["csv"],
            max_upload_size=5,
            help=(
                "O processamento é feito localmente. "
                "Não utilize logs reais sem autorização."
            ),
        )

        executar = st.form_submit_button(
            "Analisar e salvar alertas",
            type="primary",
        )

    if not executar:
        return

    if arquivo is None:
        st.warning(
            "Selecione um arquivo CSV antes de analisar."
        )
        return

    try:
        eventos, alertas, inseridos = analisar_upload(
            arquivo
        )

    except (
        ArquivoInvalido,
        ErroRepositorio,
        ValueError,
    ) as exc:
        st.error(str(exc))
        return

    except OSError:
        st.error(
            "Não foi possível processar "
            "o arquivo enviado."
        )
        return

    st.success(
        "Análise concluída com sucesso."
    )

    coluna1, coluna2, coluna3 = st.columns(3)

    coluna1.metric(
        "Eventos analisados",
        eventos,
    )

    coluna2.metric(
        "Alertas detectados",
        alertas,
    )

    coluna3.metric(
        "Novos alertas salvos",
        inseridos,
    )

    if alertas > inseridos:
        st.info(
            f"{alertas - inseridos} alerta(s) "
            "já existiam no histórico."
        )


def obter_filtros(
    periodo: tuple[date, date] | None,
) -> dict:
    with st.sidebar:
        st.header("Filtros")

        severidade = st.selectbox(
            "Severidade",
            ["TODAS", "ALTA", "MEDIA", "BAIXA"],
        )

        tipo = st.selectbox(
            "Tipo de alerta",
            [
                "TODOS",
                "Falhas de login",
                "Pico HTTP",
            ],
        )

        ip = st.text_input(
            "Endereço IP",
            placeholder="Ex.: 192.0.2.10",
            max_chars=45,
        )

        if periodo is not None:
            data_inicio = st.date_input(
                "Data inicial (UTC)",
                value=periodo[0],
            )

            data_fim = st.date_input(
                "Data final (UTC)",
                value=periodo[1],
            )
        else:
            data_inicio = None
            data_fim = None

        st.divider()

        st.caption(
            "Os filtros são aplicados no SQLite. "
            "Os horários são apresentados em UTC."
        )

    mapa_tipos = {
        "TODOS": None,
        "Falhas de login": "falhas_login",
        "Pico HTTP": "pico_http",
    }

    return {
        "severidade": (
            None
            if severidade == "TODAS"
            else severidade
        ),
        "tipo": mapa_tipos[tipo],
        "ip": ip.strip() or None,
        "data_inicio": data_inicio,
        "data_fim": data_fim,
    }


def exibir_indicadores(
    resumo: ResumoDashboard,
) -> None:
    colunas = st.columns(5)

    colunas[0].metric(
        "Total de alertas",
        resumo.total,
    )

    colunas[1].metric(
        "Alta",
        resumo.alta,
    )

    colunas[2].metric(
        "Média",
        resumo.media,
    )

    colunas[3].metric(
        "Baixa",
        resumo.baixa,
    )

    colunas[4].metric(
        "IPs distintos",
        resumo.ips_unicos,
    )


def exibir_graficos(
    resumo: ResumoDashboard,
) -> None:
    esquerda, direita = st.columns(2)

    with esquerda:
        st.subheader(
            "Alertas por severidade"
        )

        st.bar_chart(
            [
                {
                    "Severidade": "ALTA",
                    "Alertas": resumo.alta,
                },
                {
                    "Severidade": "MEDIA",
                    "Alertas": resumo.media,
                },
                {
                    "Severidade": "BAIXA",
                    "Alertas": resumo.baixa,
                },
            ],
            x="Severidade",
            y="Alertas",
            sort=False,
        )

    with direita:
        st.subheader(
            "Evolução dos alertas"
        )

        if len(resumo.evolucao) == 1:
            st.bar_chart(
                resumo.evolucao,
                x="Dia",
                y="Alertas",
            )

            st.caption(
                "Todos os alertas filtrados "
                "ocorreram no mesmo dia."
            )
        else:
            st.line_chart(
                resumo.evolucao,
                x="Dia",
                y="Alertas",
            )


def formatar_utc(valor: str) -> str:
    horario = datetime.fromisoformat(
        valor
    ).astimezone(timezone.utc)

    return horario.strftime(
        "%d/%m/%Y %H:%M:%S UTC"
    )


def exibir_tabela(
    pagina: PaginaAlertas,
) -> None:
    linhas = dados_tabela(
        pagina.registros
    )

    for linha in linhas:
        linha["Início (UTC)"] = formatar_utc(
            linha["Início (UTC)"]
        )
        linha["Fim (UTC)"] = formatar_utc(
            linha["Fim (UTC)"]
        )

    st.dataframe(
        linhas,
        use_container_width=True,
        hide_index=True,
    )


def exibir_paginacao(
    repositorio: RepositorioDashboard,
    resumo: ResumoDashboard,
    filtros: dict,
) -> None:
    st.subheader("Histórico de alertas")

    coluna1, coluna2 = st.columns(2)

    with coluna1:
        tamanho = st.selectbox(
            "Alertas por página",
            [20, 50, 100],
        )

    total_paginas = max(
        1,
        (resumo.total + tamanho - 1) // tamanho,
    )

    with coluna2:
        numero_pagina = st.number_input(
            "Página",
            min_value=1,
            max_value=total_paginas,
            value=1,
            step=1,
        )

    pagina = repositorio.consultar_pagina(
        pagina=int(numero_pagina),
        tamanho_pagina=tamanho,
        **filtros,
    )

    exibir_tabela(pagina)

    primeiro = (
        (pagina.pagina - 1) * tamanho + 1
    )

    ultimo = (
        primeiro + len(pagina.registros) - 1
    )

    st.caption(
        f"Exibindo {primeiro} a {ultimo} "
        f"de {pagina.total} alertas filtrados. "
        f"Página {pagina.pagina} "
        f"de {pagina.total_paginas}."
    )


def main() -> None:
    st.set_page_config(
        page_title="LogGuard | Security Dashboard",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    st.title("🛡️ LogGuard")

    st.caption(
        "Security Dashboard | "
        "Análise local de logs e alertas"
    )

    st.markdown(
        "Monitore eventos suspeitos, "
        "consulte alertas armazenados "
        "e analise novos arquivos CSV."
    )

    with st.expander(
        "Importar e analisar um CSV",
        expanded=False,
    ):
        exibir_importacao()

    st.divider()
    st.subheader("Visão geral")

    repositorio = RepositorioDashboard(
        BANCO
    )

    try:
        periodo = repositorio.consultar_periodo()

        filtros = obter_filtros(
            periodo
        )

        resumo = repositorio.consultar_resumo(
            **filtros
        )

    except (
        ErroRepositorio,
        ValueError,
    ) as exc:
        st.error(str(exc))
        st.stop()

    exibir_indicadores(resumo)

    if resumo.total == 0:
        st.info(
            "Nenhum alerta encontrado para "
            "os filtros selecionados. "
            "Importe um CSV ou ajuste os filtros."
        )
        return

    st.divider()

    exibir_graficos(resumo)

    st.divider()

    try:
        exibir_paginacao(
            repositorio,
            resumo,
            filtros,
        )

    except (
        ErroRepositorio,
        ValueError,
    ) as exc:
        st.error(str(exc))
        st.stop()


if __name__ == "__main__":
    main()
