
import tempfile
import unittest
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from dashboard import formatar_utc
from logguard.analisador import Alerta
from logguard.consultas_dashboard import RepositorioDashboard


class TestConsultasDashboard(unittest.TestCase):
    def setUp(self) -> None:
        self.diretorio = tempfile.TemporaryDirectory()
        self.addCleanup(self.diretorio.cleanup)

        self.caminho = (
            Path(self.diretorio.name)
            / "historico.sqlite3"
        )

        self.repo = RepositorioDashboard(
            self.caminho
        )

        dia20 = datetime(
            2026,
            11,
            20,
            12,
            tzinfo=timezone.utc,
        )

        dia21 = dia20 + timedelta(days=1)

        alertas = [
            Alerta(
                ip="192.0.2.10",
                quantidade=5,
                inicio=dia20,
                fim=dia20 + timedelta(minutes=1),
                tipo="falhas_login",
                severidade="ALTA",
            ),
            Alerta(
                ip="192.0.2.10",
                quantidade=5,
                inicio=dia20 + timedelta(hours=2),
                fim=dia20 + timedelta(
                    hours=2,
                    minutes=4,
                ),
                tipo="falhas_login",
                severidade="MEDIA",
            ),
            Alerta(
                ip="198.51.100.20",
                quantidade=5,
                inicio=dia21,
                fim=dia21 + timedelta(seconds=40),
                tipo="pico_http",
                severidade="ALTA",
                status=403,
            ),
            Alerta(
                ip="198.51.100.20",
                quantidade=5,
                inicio=dia21 + timedelta(hours=6),
                fim=dia21 + timedelta(
                    hours=6,
                    minutes=4,
                ),
                tipo="pico_http",
                severidade="BAIXA",
                status=404,
            ),
        ]

        self.assertEqual(
            self.repo.salvar(alertas),
            4,
        )

    def test_calcula_todos_os_indicadores(self) -> None:
        resumo = self.repo.consultar_resumo()

        self.assertEqual(resumo.total, 4)
        self.assertEqual(resumo.alta, 2)
        self.assertEqual(resumo.media, 1)
        self.assertEqual(resumo.baixa, 1)
        self.assertEqual(resumo.ips_unicos, 2)

    def test_indicadores_nao_dependem_da_pagina(
        self,
    ) -> None:
        pagina = self.repo.consultar_pagina(
            pagina=1,
            tamanho_pagina=2,
        )

        resumo = self.repo.consultar_resumo()

        self.assertEqual(len(pagina.registros), 2)
        self.assertEqual(pagina.total, 4)
        self.assertEqual(resumo.total, 4)

    def test_filtra_severidade_no_banco(self) -> None:
        resumo = self.repo.consultar_resumo(
            severidade="ALTA"
        )

        self.assertEqual(resumo.total, 2)
        self.assertEqual(resumo.alta, 2)
        self.assertEqual(resumo.media, 0)
        self.assertEqual(resumo.baixa, 0)

    def test_combina_quatro_filtros(self) -> None:
        resumo = self.repo.consultar_resumo(
            severidade="ALTA",
            tipo="pico_http",
            ip="198.51.100.20",
            data_inicio=date(2026, 11, 21),
            data_fim=date(2026, 11, 21),
        )

        self.assertEqual(resumo.total, 1)
        self.assertEqual(resumo.ips_unicos, 1)

    def test_filtra_periodo_inclusivo(self) -> None:
        resumo = self.repo.consultar_resumo(
            data_inicio=date(2026, 11, 20),
            data_fim=date(2026, 11, 20),
        )

        self.assertEqual(resumo.total, 2)

    def test_evolucao_considera_todo_historico(
        self,
    ) -> None:
        resumo = self.repo.consultar_resumo()

        self.assertEqual(
            resumo.evolucao,
            [
                {
                    "Dia": "2026-11-20",
                    "Alertas": 2,
                },
                {
                    "Dia": "2026-11-21",
                    "Alertas": 2,
                },
            ],
        )

    def test_consulta_periodo_completo(self) -> None:
        periodo = self.repo.consultar_periodo()

        self.assertEqual(
            periodo,
            (
                date(2026, 11, 20),
                date(2026, 11, 21),
            ),
        )

    def test_banco_vazio(self) -> None:
        vazio = RepositorioDashboard(
            Path(self.diretorio.name)
            / "vazio.sqlite3"
        )

        self.assertIsNone(
            vazio.consultar_periodo()
        )

        resumo = vazio.consultar_resumo()

        self.assertEqual(resumo.total, 0)
        self.assertEqual(resumo.ips_unicos, 0)
        self.assertEqual(resumo.evolucao, [])

    def test_rejeita_filtro_invalido(self) -> None:
        with self.assertRaises(ValueError):
            self.repo.consultar_resumo(
                severidade="ALTA' OR 1=1 --"
            )

        self.assertEqual(
            self.repo.consultar_resumo().total,
            4,
        )

    def test_formata_data_para_utc(self) -> None:
        resultado = formatar_utc(
            "2026-11-22T12:00:00+03:00"
        )

        self.assertEqual(
            resultado,
            "22/11/2026 09:00:00 UTC",
        )


if __name__ == "__main__":
    unittest.main()
