
import sqlite3
from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime

from logguard.repositorio import (
    ErroRepositorio,
    RepositorioAlertas,
)


@dataclass(frozen=True)
class ResumoDashboard:
    total: int
    alta: int
    media: int
    baixa: int
    ips_unicos: int
    evolucao: list[dict]


class RepositorioDashboard(RepositorioAlertas):
    def consultar_periodo(
        self,
    ) -> tuple[date, date] | None:
        try:
            with closing(
                self._conectar()
            ) as conexao:
                with conexao:
                    self._criar_tabela(conexao)

                    linha = conexao.execute(
                        """
                        SELECT
                            MIN(inicio) AS primeira,
                            MAX(inicio) AS ultima
                        FROM alertas
                        """
                    ).fetchone()

            if (
                linha["primeira"] is None
                or linha["ultima"] is None
            ):
                return None

            return (
                datetime.fromisoformat(
                    linha["primeira"]
                ).date(),
                datetime.fromisoformat(
                    linha["ultima"]
                ).date(),
            )

        except sqlite3.Error as exc:
            raise ErroRepositorio(
                "Falha ao consultar o período "
                "dos alertas."
            ) from exc

    def consultar_resumo(
        self,
        severidade: str | None = None,
        tipo: str | None = None,
        ip: str | None = None,
        data_inicio: date | None = None,
        data_fim: date | None = None,
    ) -> ResumoDashboard:
        condicoes, parametros = (
            self._filtros_paginacao(
                severidade,
                tipo,
                ip,
                data_inicio,
                data_fim,
            )
        )

        try:
            with closing(
                self._conectar()
            ) as conexao:
                with conexao:
                    self._criar_tabela(conexao)

                    resumo = conexao.execute(
                        f"""
                        SELECT
                            COUNT(*) AS total,
                            COUNT(DISTINCT ip)
                                AS ips_unicos,
                            COALESCE(
                                SUM(
                                    CASE
                                        WHEN severidade = 'ALTA'
                                        THEN 1 ELSE 0
                                    END
                                ), 0
                            ) AS alta,
                            COALESCE(
                                SUM(
                                    CASE
                                        WHEN severidade = 'MEDIA'
                                        THEN 1 ELSE 0
                                    END
                                ), 0
                            ) AS media,
                            COALESCE(
                                SUM(
                                    CASE
                                        WHEN severidade = 'BAIXA'
                                        THEN 1 ELSE 0
                                    END
                                ), 0
                            ) AS baixa
                        FROM alertas
                        WHERE {condicoes}
                        """,
                        parametros,
                    ).fetchone()

                    dias = conexao.execute(
                        f"""
                        SELECT
                            substr(inicio, 1, 10) AS dia,
                            COUNT(*) AS quantidade
                        FROM alertas
                        WHERE {condicoes}
                        GROUP BY substr(inicio, 1, 10)
                        ORDER BY dia ASC
                        """,
                        parametros,
                    ).fetchall()

            return ResumoDashboard(
                total=int(resumo["total"]),
                alta=int(resumo["alta"]),
                media=int(resumo["media"]),
                baixa=int(resumo["baixa"]),
                ips_unicos=int(resumo["ips_unicos"]),
                evolucao=[
                    {
                        "Dia": linha["dia"],
                        "Alertas": linha["quantidade"],
                    }
                    for linha in dias
                ],
            )

        except sqlite3.Error as exc:
            raise ErroRepositorio(
                "Falha ao calcular os indicadores "
                "do dashboard."
            ) from exc
