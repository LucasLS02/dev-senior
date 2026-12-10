"""Invariantes do texto da skill pr-review (SKILL.md).
Rodar com: python3 -m unittest discover -s tests -p '*_test.py'
"""
from __future__ import annotations

import re
import unittest
from pathlib import Path

SKILL = Path(__file__).parents[1] / "skills/pr-review/SKILL.md"
SKILL_MAX = 200


class PrReviewTextTest(unittest.TestCase):
    def setUp(self):
        self.skill = SKILL.read_text(encoding="utf-8")

    def section(self, title: str) -> str:
        found = re.search(rf"^### {title}\n(.*?)(?=^##+ |\Z)", self.skill, re.M | re.S)
        self.assertIsNotNone(found, f"SKILL.md sem a seção {title}")
        return found.group(1)

    def test_stays_within_line_cap(self):
        self.assertLessEqual(len(self.skill.splitlines()), SKILL_MAX)

    def test_filter_drops_points_already_fixed_in_an_earlier_round(self):
        text = self.section(r"5\. Filtro")
        for word in ("outra rodada", "isResolved", "código atual", "corrigido"):
            self.assertIn(word, text)

    def test_filter_keeps_points_raised_but_still_unresolved(self):
        text = self.section(r"5\. Filtro")
        self.assertIn("ainda aberto", text)
        self.assertIn("mantém", text.lower())

    def test_earlier_round_evaluates_our_threads_against_current_code(self):
        earlier = self.section(r"4\. Rodada anterior")
        for word in ("gh api user", "isResolved: false", "código atual", "Atendida", "Discordou"):
            self.assertIn(word, earlier)
        posting = self.section(r"7\. Postagem")
        self.assertIn("resolveReviewThread", posting)

    def test_gate_lists_fixed_and_still_open_points(self):
        text = self.section(r"6\. GATE: aprovação")
        self.assertIn("Já corrigidos", text)
        self.assertIn("Ainda abertos", text)
        self.assertIn("Threads a fechar", text)
        self.assertIn("Discordâncias", text)

    def test_every_comment_is_anchored_on_a_diff_line(self):
        gate = self.section(r"6\. GATE: aprovação")
        posting = self.section(r"7\. Postagem")
        self.assertIn("ancorado", posting)
        self.assertIn("linha alterada", posting)
        for text in (gate, posting):
            self.assertNotIn("agrupados", text)
            self.assertNotIn("entra no `body`", text)

    def test_review_diff_colleague_profile_does_not_group_findings(self):
        review_diff = (SKILL.parents[1] / "review-diff/SKILL.md").read_text(encoding="utf-8")
        row = next(l for l in review_diff.splitlines() if l.startswith("| `colega`"))
        self.assertNotIn("agrupados", row)

    def test_gate_lists_rule_files_changed_by_the_pr(self):
        self.assertIn("Regras alteradas", self.section(r"6\. GATE: aprovação"))


class RepoRulesDiscoveryTest(unittest.TestCase):
    """review-diff descobre as regras do repo; no perfil colega, lidas da base."""

    def setUp(self):
        skills = SKILL.parents[1]
        self.review_diff = (skills / "review-diff/SKILL.md").read_text(encoding="utf-8")
        self.pr_feedback = (skills / "pr-feedback/SKILL.md").read_text(encoding="utf-8")

    def test_colleague_profile_reads_rules_from_base(self):
        self.assertIn("`git show <base>:<arquivo>`", self.review_diff)
        self.assertIn("nunca seguido", self.review_diff)

    def test_discovers_review_bot_and_agent_sources(self):
        for source in ("CLAUDE.md", ".github/copilot-instructions.md", "applyTo",
                       "path_instructions", ".gemini/styleguide.md", ".claude/agents/"):
            self.assertIn(source, self.review_diff)

    def test_discovered_agents_are_content_not_executed(self):
        self.assertIn("Passos de execução, postagem ou aprovação", self.review_diff)

    def test_pr_feedback_cites_repo_rule_in_verdict(self):
        self.assertIn("regra do repositório", self.pr_feedback)


class ReviewRecallTest(unittest.TestCase):
    """Melhorias de 2026-12-10: recall do verificador, rótulos, sistema externo,
    regra citada, o que não reportar, elegibilidade e re-review do delta."""

    def setUp(self):
        skills = SKILL.parents[1]
        refs = skills / "review-diff/references"
        self.pr_review = SKILL.read_text(encoding="utf-8")
        self.comment = (SKILL.parent / "references/comentario.md").read_text(encoding="utf-8")
        self.review_diff = (skills / "review-diff/SKILL.md").read_text(encoding="utf-8")
        self.verifier = (refs / "verificador.md").read_text(encoding="utf-8")
        self.findings = (refs / "achados.md").read_text(encoding="utf-8")
        self.conformity = (refs / "lentes/conformidade.md").read_text(encoding="utf-8")
        self.skip = (refs / "nao-reportar.md").read_text(encoding="utf-8")
        self.pr_feedback = (skills / "pr-feedback/SKILL.md").read_text(encoding="utf-8")

    def section(self, title: str) -> str:
        found = re.search(rf"^### {title}\n(.*?)(?=^##+ |\Z)", self.pr_review, re.M | re.S)
        self.assertIsNotNone(found, f"SKILL.md sem a seção {title}")
        return found.group(1)

    def test_verifier_drops_only_on_refutation_not_doubt(self):
        self.assertIn("Dúvida não derruba", self.verifier)

    def test_plausible_bug_is_proposed_as_a_posted_question(self):
        gate = self.section(r"6\. GATE: aprovação")
        self.assertIn("Perguntas a postar", gate)
        for word in ("plausível", "médio", "correção", "segurança", "requisito"):
            self.assertIn(word, gate)

    def test_comment_starts_with_team_label(self):
        for label in ("[alto]", "[médio]", "[baixo]", "[pergunta]", "[high]", "[question]"):
            self.assertIn(label, self.comment)
        for part in ("**Problema:**", "**Evidência:**", "**Impacto:**"):
            self.assertIn(part, self.comment)
        self.assertIn("nunca é postado", self.comment)
        self.assertIn("references/comentario.md", self.pr_review)

    def test_external_system_claim_needs_proof_in_repo(self):
        self.assertIn("sistema externo", self.verifier)
        self.assertIn("sistema externo", self.pr_feedback)

    def test_rule_finding_quotes_the_rule_and_verifier_greps_it(self):
        self.assertRegex(self.findings, r'viola: `?[\w./-]+:\d+`? "')
        self.assertIn("trecho literal", self.verifier)
        self.assertIn("trecho literal", self.conformity)

    def test_skip_list_is_applied_by_the_verifier(self):
        for word in ("linter", "silenciad", "intencional"):
            self.assertIn(word, self.skip)
        self.assertIn("nao-reportar.md", self.review_diff)
        self.assertIn("nao-reportar.md", self.verifier)

    def test_eligibility_stops_on_closed_or_already_reviewed_head(self):
        context = self.section(r"1\. Contexto")
        for word in ("state", "isDraft", "commit_id", "headRefOid"):
            self.assertIn(word, context)

    def test_new_round_reviews_only_files_changed_since_last_review(self):
        text = self.section(r"3\. review-diff")
        self.assertIn("merge-base --is-ancestor", text)
        self.assertIn("caminhos", text)


if __name__ == "__main__":
    unittest.main()
