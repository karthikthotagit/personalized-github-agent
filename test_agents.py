"""
Unit tests for GitHub Repository Agent
Tests core functionality of all four agents
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from agents import (
    ReviewerAgent, PlannerAgent, WriterAgent, GatekeeperAgent,
    ReviewAnalysis, Draft, ChangeCategory, RiskLevel, ActionDecision
)


class TestReviewerAgent:
    """Test Reviewer Agent functionality"""
    
    def test_analyze_diff_structure(self):
        """Test that analyzer returns proper structure"""
        reviewer = ReviewerAgent()
        
        # Mock LLM response
        mock_response = {
            "category": "feature",
            "risk_level": "medium",
            "decision": "create_pr",
            "summary": "Test summary",
            "issues_found": ["Issue 1"],
            "improvements_suggested": ["Improvement 1"],
            "reasoning": "Test reasoning",
            "confidence": 0.85
        }
        
        reviewer.llm.generate_json = Mock(return_value=mock_response)
        
        result = reviewer.analyze_diff("diff", ["file.py"], None)
        
        assert isinstance(result, ReviewAnalysis)
        assert result.category == ChangeCategory.FEATURE
        assert result.risk_level == RiskLevel.MEDIUM
        assert result.decision == ActionDecision.CREATE_PR
        assert result.confidence == 0.85

    def test_analyze_identifies_security_issues(self):
        """Test that reviewer identifies security issues"""
        reviewer = ReviewerAgent()
        
        mock_response = {
            "category": "security",
            "risk_level": "high",
            "decision": "create_issue",
            "summary": "SQL injection vulnerability",
            "issues_found": ["Unsanitized SQL query"],
            "improvements_suggested": ["Use parameterized queries"],
            "reasoning": "Direct SQL string concatenation",
            "confidence": 0.95
        }
        
        reviewer.llm.generate_json = Mock(return_value=mock_response)
        
        result = reviewer.analyze_diff("SELECT * FROM users WHERE id = " + str(user_id), 
                                      ["db.py"], None)
        
        assert result.category == ChangeCategory.SECURITY
        assert result.risk_level == RiskLevel.HIGH
        assert len(result.issues_found) > 0


class TestLLMClientOllama:
    """Simple tests for the Ollama provider in LLMClient"""

    def test_ollama_init_and_generate(self, monkeypatch):
        # simulate successful /api/tags response
        import requests

        class DummyResponse:
            status_code = 200
            def json(self):
                return {"tags": []}

            def raise_for_status(self):
                pass

        monkeypatch.setattr(requests, 'get', lambda url, timeout=None: DummyResponse())
        monkeypatch.setattr(requests, 'post', lambda url, json, timeout=None: DummyResponse())

        from llm import LLMClient

        client = LLMClient(provider="ollama", model="test-model")
        assert client.provider == "ollama"
        # test generate uses requests.post and returns empty string from DummyResponse
        resp = client.generate([{"role": "user", "content": "hello"}])
        assert isinstance(resp, str)


class TestPlannerAgent:
    """Test Planner Agent functionality"""
    
    def test_plan_from_analysis(self):
        """Test that planner creates plan from analysis"""
        planner = PlannerAgent()
        
        analysis = ReviewAnalysis(
            category=ChangeCategory.BUGFIX,
            risk_level=RiskLevel.MEDIUM,
            decision=ActionDecision.CREATE_ISSUE,
            summary="Bug in auth",
            issues_found=["Issue 1"],
            improvements_suggested=["Fix 1"],
            evidence={"reasoning": "test"},
            confidence=0.8
        )
        
        plan = planner.plan_action(analysis)
        
        assert plan["decision"] == "create_issue"
        assert plan["requires_user_approval"] is True
        assert "priority" in plan

    def test_plan_from_explicit_instruction(self):
        """Test planner handles explicit instructions"""
        planner = PlannerAgent()
        
        analysis = ReviewAnalysis(
            category=ChangeCategory.FEATURE,
            risk_level=RiskLevel.LOW,
            decision=ActionDecision.NO_ACTION,
            summary="",
            issues_found=[],
            improvements_suggested=[],
            evidence={},
            confidence=0.0
        )
        
        plan = planner.plan_action(analysis, explicit_instruction="Add rate limiting")
        
        assert "instruction" in plan["decision"]


class TestWriterAgent:
    """Test Writer Agent functionality"""
    
    def test_draft_issue_structure(self):
        """Test that writer creates issue with required fields"""
        writer = WriterAgent()
        
        mock_response = {
            "title": "Test Issue",
            "body": "Test body content",
            "labels": ["bug", "critical"]
        }
        
        writer.llm.generate_json = Mock(return_value=mock_response)
        
        analysis = ReviewAnalysis(
            category=ChangeCategory.BUGFIX,
            risk_level=RiskLevel.HIGH,
            decision=ActionDecision.CREATE_ISSUE,
            summary="Critical bug found",
            issues_found=["Issue 1"],
            improvements_suggested=[],
            evidence={"test": "data"},
            confidence=0.9
        )
        
        draft = writer.draft_issue(analysis)
        
        assert isinstance(draft, Draft)
        assert draft.type == "issue"
        assert draft.title == "Test Issue"
        assert draft.body == "Test body content"
        assert "bug" in draft.labels
        assert draft.risk_level == "high"

    def test_draft_pr_structure(self):
        """Test that writer creates PR with required fields"""
        writer = WriterAgent()
        
        mock_response = {
            "title": "Test PR",
            "body": "## Summary\n\nTest changes",
            "labels": ["enhancement"]
        }
        
        writer.llm.generate_json = Mock(return_value=mock_response)
        
        analysis = ReviewAnalysis(
            category=ChangeCategory.FEATURE,
            risk_level=RiskLevel.LOW,
            decision=ActionDecision.CREATE_PR,
            summary="New feature",
            issues_found=[],
            improvements_suggested=["Suggestion 1"],
            evidence={"test": "data"},
            confidence=0.85
        )
        
        draft = writer.draft_pr(analysis)
        
        assert isinstance(draft, Draft)
        assert draft.type == "pr"
        assert draft.title == "Test PR"
        assert "## Summary" in draft.body


class TestGatekeeperAgent:
    """Test Gatekeeper Agent functionality"""
    
    def test_reflect_pass_verdict(self):
        """Test gatekeeper gives PASS verdict for good draft"""
        gatekeeper = GatekeeperAgent()
        
        mock_response = {
            "verdict": "PASS",
            "issues": [],
            "suggestions": [],
            "reasoning": "Draft is complete and well-structured"
        }
        
        gatekeeper.llm.generate_json = Mock(return_value=mock_response)
        
        draft = Draft(
            type="issue",
            title="Good Issue",
            body="## Problem\n\nClear description\n\n## Acceptance Criteria\n\n- [ ] Test 1",
            labels=["bug"],
            risk_level="high"
        )
        
        reflection = gatekeeper.reflect_on_draft(draft)
        
        assert reflection["verdict"] == "PASS"
        assert len(reflection["issues"]) == 0

    def test_reflect_fail_verdict(self):
        """Test gatekeeper gives FAIL verdict for incomplete draft"""
        gatekeeper = GatekeeperAgent()
        
        mock_response = {
            "verdict": "FAIL",
            "issues": ["Missing acceptance criteria", "Vague language"],
            "suggestions": ["Add specific criteria", "Be more specific"],
            "reasoning": "Draft incomplete"
        }
        
        gatekeeper.llm.generate_json = Mock(return_value=mock_response)
        
        draft = Draft(
            type="issue",
            title="Vague Issue",
            body="Something is wrong",
            labels=[],
            risk_level="unknown"
        )
        
        reflection = gatekeeper.reflect_on_draft(draft)
        
        assert reflection["verdict"] == "FAIL"
        assert len(reflection["issues"]) > 0


class TestMultiAgentIntegration:
    """Test multi-agent workflow integration"""
    
    def test_full_review_to_draft_workflow(self):
        """Test complete workflow from review to draft"""
        reviewer = ReviewerAgent()
        planner = PlannerAgent()
        writer = WriterAgent()
        gatekeeper = GatekeeperAgent()
        
        # Mock reviewer
        review_response = {
            "category": "feature",
            "risk_level": "low",
            "decision": "create_pr",
            "summary": "New feature",
            "issues_found": [],
            "improvements_suggested": ["Add logging"],
            "reasoning": "Good change",
            "confidence": 0.9
        }
        reviewer.llm.generate_json = Mock(return_value=review_response)
        
        # Step 1: Review
        analysis = reviewer.analyze_diff("diff", ["file.py"], None)
        assert analysis.decision == ActionDecision.CREATE_PR
        
        # Step 2: Plan
        plan = planner.plan_action(analysis)
        assert "pr" in plan["decision"] or plan["decision"] == "create_pr"
        
        # Step 3: Write
        writer_response = {
            "title": "New Feature",
            "body": "Adds new functionality",
            "labels": ["enhancement"]
        }
        writer.llm.generate_json = Mock(return_value=writer_response)
        draft = writer.draft_pr(analysis)
        assert draft.type == "pr"
        
        # Step 4: Reflect
        gatekeeper_response = {
            "verdict": "PASS",
            "issues": [],
            "suggestions": [],
            "reasoning": "Good PR"
        }
        gatekeeper.llm.generate_json = Mock(return_value=gatekeeper_response)
        reflection = gatekeeper.reflect_on_draft(draft)
        assert reflection["verdict"] == "PASS"


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_diff(self):
        """Test handling of empty diff"""
        reviewer = ReviewerAgent()
        reviewer.llm.generate_json = Mock(return_value={
            "category": "unknown",
            "risk_level": "low",
            "decision": "no_action",
            "summary": "No changes",
            "issues_found": [],
            "improvements_suggested": [],
            "reasoning": "Empty diff",
            "confidence": 1.0
        })
        
        result = reviewer.analyze_diff("", [], None)
        assert result.decision == ActionDecision.NO_ACTION

    def test_missing_response_fields(self):
        """Test handling of incomplete LLM responses"""
        reviewer = ReviewerAgent()
        reviewer.llm.generate_json = Mock(return_value={
            "category": "feature"
            # Missing other fields
        })
        
        # Should not crash, use defaults
        result = reviewer.analyze_diff("diff", ["file.py"], None)
        assert result is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
