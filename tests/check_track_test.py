"""Contratos determinísticos da reconciliação de acompanhamento."""
import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).parents[1] / "skills/track/scripts/check_track.py"
spec = importlib.util.spec_from_file_location("check_track", SCRIPT)
track = importlib.util.module_from_spec(spec)
spec.loader.exec_module(track)


class TrackTest(unittest.TestCase):
    def test_publication_requires_approved_spec_and_ready_progress(self):
        self.assertEqual(track.local_events("Status: rascunho", ""), [])
        self.assertEqual(track.local_events("Status: aprovado", ""), [])
        self.assertEqual(track.local_events("Status: aprovado", PROGRESS), ["início"])

    def test_escalations_only_block_on_external_dependency(self):
        progress = PROGRESS + "\n## Escaladas e decisões\n" + ESCALATION
        self.assertEqual(track.local_events("Status: aprovado", progress),
                         ["início", "impedimento 1"])
        self.assertEqual(track.local_events("Status: aprovado", progress.replace("S1", "S2")),
                         ["início"])
        self.assertEqual(track.local_events("Status: aprovado", progress.replace("Decisão: pendente", "Decisão: manter")),
                         ["início", "impedimento 1", "decisão 1"])

    def test_delivery_requires_convergence_and_no_pending_escalation(self):
        done = PROGRESS.replace("| T1 | pendente |", "| T1 | concluída |")
        spec = "Status: aprovado\n## Tarefas\n### T1 Fazer\n"
        self.assertNotIn("entrega", track.local_events(spec, done))
        self.assertIn("entrega", track.local_events(spec, done, converged=True))
        self.assertNotIn("entrega", track.local_events(spec, done + "\n## Escaladas e decisões\n" + ESCALATION, converged=True))

    def test_missing_tasks_and_incomplete_readiness_do_not_publish_delivery(self):
        spec = "Status: aprovado\n## Tarefas\n### T1 Fazer\n### T2 Rever\n"
        done = PROGRESS.replace("| T1 | pendente |", "| T1 | concluída |")
        self.assertNotIn("entrega", track.local_events(spec, done, converged=True))
        self.assertEqual(track.local_events(spec, done.replace("| Árvore limpa | ok |\n", "")), [])

    def test_tracker_format_requires_context_and_authorization_scope(self):
        self.assertTrue(track.validate_tracker("# Acompanhamento\n"))
        self.assertEqual(track.validate_tracker(TRACKER), [])
        self.assertTrue(track.validate_tracker(TRACKER.replace("Rotina: não concedida", "Rotina: concedida")))

    def test_remote_events_prevent_repeated_comments_without_cache(self):
        comments = ["Começamos.\n\n— fluxo: fluxo-abc início"]
        self.assertEqual(track.missing_events(["início", "entrega"], comments, "fluxo-abc"), ["entrega"])
        self.assertEqual(track.missing_events(["início"], comments, "fluxo-def"), ["início"])
        self.assertEqual(track.missing_events(["início"], ["— fluxo: fluxo-abc início extra"], "fluxo-abc"), ["início"])

    def test_section_conflict_and_leak(self):
        self.assertTrue(track.section_conflict("manual", "nova", None))
        self.assertFalse(track.section_conflict("igual", "igual", None))
        self.assertFalse(track.section_conflict("antiga", "nova", track.section_hash("antiga")))
        self.assertTrue(track.section_conflict("", "nova", track.section_hash("antiga")))
        self.assertTrue(track.has_leak("/Users/pessoa/arquivo"))
        self.assertTrue(track.has_leak("veja app/foo.py:42"))
        self.assertTrue(track.has_leak("veja app/foo.py"))
        self.assertFalse(track.has_leak("AC-001 foi verificado"))
        self.assertFalse(track.has_leak("PR https://github.com/owner/repo/pull/1"))

    def test_multiple_gates_recognize_external_block(self):
        progress = PROGRESS + "\n## Escaladas e decisões\n" + ESCALATION.replace("S1", "G6, S1")
        self.assertIn("impedimento 1", track.local_events("Status: aprovado", progress))

    def test_duplicate_escalation_ids_are_rejected(self):
        progress = PROGRESS + "\n## Escaladas e decisões\n" + ESCALATION + ESCALATION
        with self.assertRaises(ValueError):
            track.local_events("Status: aprovado", progress)

    def test_diff_compares_remote_and_preserves_conflicting_description(self):
        desired = {"section": "nova", "status": "em andamento", "blocked": True,
                   "events": ["início"], "marker": "fluxo-abc"}
        remote = {"section": "editada", "status": "em review", "blocked": False,
                  "comments": []}
        result = track.reconcile(desired, remote, track.section_hash("antiga"))
        self.assertEqual(result, {"section": "conflito", "status": True,
                                  "blocked": True, "events": ["início"]})
        desired["section"] = "editada"
        remote.update({"status": "em andamento", "blocked": True,
                       "comments": ["— fluxo: fluxo-abc início"]})
        self.assertEqual(track.reconcile(desired, remote, None),
                         {"section": "igual", "status": False, "blocked": False, "events": []})


    def test_estimate_sums_three_points_and_schedules_business_days(self):
        result = track.estimate({"tasks": [{"id": "T1", "o": 2, "m": 4, "p": 12},
                                           {"id": "T2", "o": 1, "m": 2, "p": 3}],
                                 "hours_per_day": 6, "start": "2026-12-04", "sprint_end": "2026-12-07"})
        # T1 = (2+16+12)/6 = 5; T2 = (1+8+3)/6 = 2; total 7 h → 2 dias úteis
        self.assertEqual(result["expected"], 7.0)
        self.assertEqual(result["original_estimate"], 7)
        self.assertEqual(result["basis"], "sem histórico")
        self.assertEqual((result["start"], result["finish"]), ("2026-12-04", "2026-12-07"))  # sexta → segunda
        self.assertFalse(result["exceeds_sprint"])

    def test_estimate_moves_weekend_start_and_flags_sprint_overflow(self):
        result = track.estimate({"tasks": [{"id": "T1", "o": 10, "m": 12, "p": 14}],
                                 "hours_per_day": 6, "start": "2026-12-05", "sprint_end": "2026-12-07"})
        self.assertEqual((result["start"], result["finish"]), ("2026-12-07", "2026-12-08"))
        self.assertTrue(result["exceeds_sprint"])
        raw = track.estimate({"tasks": [{"id": "T1", "o": 1, "m": 1, "p": 1}], "hours_per_day": 6,
                              "start": "2026-12-07", "sprint_end": "2026-12-07T00:00:00+00:00"})
        self.assertFalse(raw["exceeds_sprint"])  # data crua do az

    def test_estimate_corrects_by_class_history_only_with_ten_items(self):
        base = {"tasks": [{"id": "T1", "o": 4, "m": 4, "p": 4}], "hours_per_day": 6,
                "start": "2026-12-02", "sprint_end": "2026-12-07"}
        few = track.estimate({**base, "history": [{"original": 4, "completed": 8}] * 9})
        self.assertEqual((few["original_estimate"], few["correction"]), (4, None))
        many = track.estimate({**base, "history": [{"original": 4, "completed": 6}] * 10})
        self.assertEqual((many["original_estimate"], many["correction"]), (6, 1.5))
        self.assertEqual(many["basis"], "corrigida pela classe (n=10)")
        self.assertEqual(many["class_completed"], {"n": 10, "p50": 6, "p85": 6})

    def test_estimate_rejects_invalid_input(self):
        base = {"hours_per_day": 6, "start": "2026-12-02", "sprint_end": "2026-12-07"}
        for task in ({"id": "T1", "o": 5, "m": 4, "p": 6}, {"id": "T1", "o": 0, "m": 1, "p": 2},
                     {"id": "T1", "o": 1, "m": 2}, {"id": "T1", "o": True, "m": 2, "p": 3}):
            with self.assertRaises(ValueError):
                track.estimate({**base, "tasks": [task]})
        for bad in ({"tasks": []}, {"hours_per_day": 0}, {"start": "amanhã"},
                    {"history": [{"original": 0, "completed": 2}]}):
            with self.assertRaises(ValueError):
                track.estimate({**base, "tasks": [{"id": "T1", "o": 1, "m": 2, "p": 3}], **bad})


PROGRESS = """## Prontidão
| Checagem | Resultado |
| --- | --- |
| check_spec.py limpo | ok |
| Status aprovado | ok |
| Sem marcador pendente | ok |
| Árvore limpa | ok |
## Tarefas
| T | Status | Arquivos alterados | Verificação |
| --- | --- | --- | --- |
| T1 | pendente | — | — |
"""
ESCALATION = """### Escalada 1
Gatilho: S1 · Tarefa ou achado: T1
Motivo: conflito
Arquivos: app/foo.py
Efeito: indisponível
Alternativas: manter
Recomendação: manter
Decisão: pendente
"""
TRACKER = """# Acompanhamento
## Contexto
- Ferramenta: GitHub
- Projeto: owner/repo
- Repositório: github.com/owner/repo
- Pasta: exemplo
- Marcador: fluxo-123
## Vínculos
- Story: —
## Autorização
- Rotina: não concedida
- Escopo: —
- Evidência: —
## Estado observado
- Hash da seção: —
## Log
"""

if __name__ == "__main__":
    unittest.main()
