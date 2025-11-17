#!/usr/bin/env python3
"""
Heuristics for Query and Result Processing in Cortex-R Agent
10 intelligent rules to improve query processing and result quality
"""

import re
import json
from typing import Dict, List, Any, Tuple
from dataclasses import dataclass

@dataclass
class HeuristicResult:
    """Result of applying a heuristic"""
    passed: bool
    message: str
    modified_content: str = None
    confidence: float = 1.0

class QueryResultHeuristics:
    """Collection of heuristics for processing queries and results"""
    
    def __init__(self):
        self.banned_words = {
            'profanity', 'hack', 'exploit', 'malware', 'virus', 'crack',
            'pirate', 'illegal', 'bomb', 'weapon', 'drug', 'suicide'
        }
        self.sensitive_patterns = [
            r'\b(?:password|secret|key|token)\s*[:=]\s*\S+',
            r'\b(?:credit card|ssn|social security)\b',
            r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b'  # Credit card pattern
        ]
        
    def heuristic_1_banned_words_filter(self, query: str) -> HeuristicResult:
        """Remove or flag banned words from queries"""
        query_lower = query.lower()
        found_banned = [word for word in self.banned_words if word in query_lower]
        
        if found_banned:
            return HeuristicResult(
                passed=False,
                message=f"Query contains banned words: {', '.join(found_banned)}",
                confidence=0.9
            )
        
        return HeuristicResult(
            passed=True,
            message="No banned words detected",
            modified_content=query
        )
    
    def heuristic_2_sensitive_data_protection(self, content: str) -> HeuristicResult:
        """Detect and mask sensitive information"""
        modified_content = content
        found_sensitive = []
        
        for pattern in self.sensitive_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            if matches:
                found_sensitive.extend(matches)
                modified_content = re.sub(pattern, '[REDACTED]', modified_content, flags=re.IGNORECASE)
        
        if found_sensitive:
            return HeuristicResult(
                passed=True,
                message=f"Masked {len(found_sensitive)} sensitive data patterns",
                modified_content=modified_content,
                confidence=0.95
            )
        
        return HeuristicResult(
            passed=True,
            message="No sensitive data detected",
            modified_content=content
        )
    
    def heuristic_3_query_complexity_assessment(self, query: str) -> HeuristicResult:
        """Assess query complexity and suggest appropriate processing strategy"""
        word_count = len(query.split())
        question_marks = query.count('?')
        and_or_count = len(re.findall(r'\b(and|or|but|however|also)\b', query, re.IGNORECASE))
        
        complexity_score = word_count * 0.1 + question_marks * 2 + and_or_count * 1.5
        
        if complexity_score > 10:
            strategy = "multi-step"
            confidence = 0.8
        elif complexity_score > 5:
            strategy = "moderate"
            confidence = 0.9
        else:
            strategy = "simple"
            confidence = 0.95
        
        return HeuristicResult(
            passed=True,
            message=f"Query complexity: {strategy} (score: {complexity_score:.1f})",
            modified_content=strategy,
            confidence=confidence
        )
    
    def heuristic_4_result_completeness_check(self, result: str, query: str) -> HeuristicResult:
        """Check if result adequately addresses the query"""
        query_keywords = set(re.findall(r'\b\w{3,}\b', query.lower()))
        result_keywords = set(re.findall(r'\b\w{3,}\b', result.lower()))
        
        overlap = len(query_keywords.intersection(result_keywords))
        coverage = overlap / len(query_keywords) if query_keywords else 0
        
        if coverage < 0.3:
            return HeuristicResult(
                passed=False,
                message=f"Result may be incomplete (keyword coverage: {coverage:.1%})",
                confidence=0.7
            )
        
        return HeuristicResult(
            passed=True,
            message=f"Result appears complete (keyword coverage: {coverage:.1%})",
            confidence=coverage
        )
    
    def heuristic_5_json_structure_validation(self, content: str) -> HeuristicResult:
        """Validate and fix JSON structures in results"""
        try:
            # Try to find JSON-like content
            json_pattern = r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}'
            json_matches = re.findall(json_pattern, content)
            
            if json_matches:
                for json_str in json_matches:
                    try:
                        json.loads(json_str)
                    except json.JSONDecodeError as e:
                        return HeuristicResult(
                            passed=False,
                            message=f"Invalid JSON detected: {str(e)[:100]}",
                            confidence=0.9
                        )
            
            return HeuristicResult(
                passed=True,
                message="JSON structures are valid",
                modified_content=content
            )
        except Exception as e:
            return HeuristicResult(
                passed=False,
                message=f"JSON validation error: {str(e)}",
                confidence=0.5
            )
    
    def heuristic_6_mathematical_accuracy_check(self, content: str) -> HeuristicResult:
        """Verify mathematical expressions and calculations"""
        # Find mathematical expressions
        math_pattern = r'(\d+(?:\.\d+)?)\s*([+\-*/])\s*(\d+(?:\.\d+)?)\s*=\s*(\d+(?:\.\d+)?)'
        matches = re.findall(math_pattern, content)
        
        errors = []
        for match in matches:
            num1, op, num2, result = float(match[0]), match[1], float(match[2]), float(match[3])
            
            if op == '+':
                expected = num1 + num2
            elif op == '-':
                expected = num1 - num2
            elif op == '*':
                expected = num1 * num2
            elif op == '/':
                expected = num1 / num2 if num2 != 0 else float('inf')
            
            if abs(expected - result) > 0.001:
                errors.append(f"{match[0]} {op} {match[2]} = {result} (should be {expected})")
        
        if errors:
            return HeuristicResult(
                passed=False,
                message=f"Mathematical errors found: {'; '.join(errors)}",
                confidence=0.95
            )
        
        return HeuristicResult(
            passed=True,
            message="Mathematical expressions appear correct",
            confidence=0.9
        )
    
    def heuristic_7_response_length_optimization(self, content: str, query: str) -> HeuristicResult:
        """Optimize response length based on query type"""
        query_lower = query.lower()
        content_length = len(content.split())
        
        # Determine expected length based on query type
        if any(word in query_lower for word in ['summarize', 'brief', 'quick']):
            max_length = 100
            target = "concise"
        elif any(word in query_lower for word in ['explain', 'detail', 'comprehensive']):
            max_length = 500
            target = "detailed"
        elif any(word in query_lower for word in ['list', 'enumerate']):
            max_length = 200
            target = "structured"
        else:
            max_length = 300
            target = "balanced"
        
        if content_length > max_length * 1.5:
            return HeuristicResult(
                passed=False,
                message=f"Response too long for {target} query ({content_length} words, max {max_length})",
                confidence=0.8
            )
        elif content_length < max_length * 0.3:
            return HeuristicResult(
                passed=False,
                message=f"Response too short for {target} query ({content_length} words, min {int(max_length * 0.3)})",
                confidence=0.7
            )
        
        return HeuristicResult(
            passed=True,
            message=f"Response length appropriate for {target} query ({content_length} words)",
            confidence=0.9
        )
    
    def heuristic_8_factual_consistency_check(self, content: str) -> HeuristicResult:
        """Check for internal contradictions in the response"""
        sentences = re.split(r'[.!?]+', content)
        contradictions = []
        
        # Simple contradiction patterns
        contradiction_patterns = [
            (r'\bis\s+not\b', r'\bis\b'),
            (r'\bcan\s+not\b|\bcannot\b', r'\bcan\b'),
            (r'\bno\b', r'\byes\b'),
            (r'\balways\b', r'\bnever\b'),
            (r'\bincorrect\b', r'\bcorrect\b')
        ]
        
        for i, sentence1 in enumerate(sentences):
            for j, sentence2 in enumerate(sentences[i+1:], i+1):
                for neg_pattern, pos_pattern in contradiction_patterns:
                    if (re.search(neg_pattern, sentence1, re.IGNORECASE) and 
                        re.search(pos_pattern, sentence2, re.IGNORECASE)):
                        contradictions.append(f"Sentences {i+1} and {j+1} may contradict")
        
        if contradictions:
            return HeuristicResult(
                passed=False,
                message=f"Potential contradictions found: {'; '.join(contradictions[:3])}",
                confidence=0.6
            )
        
        return HeuristicResult(
            passed=True,
            message="No obvious contradictions detected",
            confidence=0.8
        )
    
    def heuristic_9_source_citation_validation(self, content: str) -> HeuristicResult:
        """Validate URLs and source citations"""
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, content)
        
        invalid_urls = []
        for url in urls:
            # Basic URL validation
            if not re.match(r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', url):
                invalid_urls.append(url)
        
        if invalid_urls:
            return HeuristicResult(
                passed=False,
                message=f"Invalid URLs detected: {', '.join(invalid_urls[:3])}",
                confidence=0.9
            )
        
        if urls:
            return HeuristicResult(
                passed=True,
                message=f"Found {len(urls)} valid URL citations",
                confidence=0.9
            )
        
        return HeuristicResult(
            passed=True,
            message="No URLs to validate",
            confidence=1.0
        )
    
    def heuristic_10_execution_safety_check(self, code_content: str) -> HeuristicResult:
        """Check code for potentially dangerous operations"""
        dangerous_patterns = [
            r'\bos\.system\b',
            r'\bsubprocess\.',
            r'\beval\s*\(',
            r'\bexec\s*\(',
            r'\b__import__\b',
            r'\bopen\s*\([^)]*[\'"]w[\'"]',  # File write operations
            r'\brmdir\b|\bunlink\b|\bremove\b',
            r'\bshutil\.rmtree\b'
        ]
        
        dangerous_found = []
        for pattern in dangerous_patterns:
            if re.search(pattern, code_content, re.IGNORECASE):
                dangerous_found.append(pattern.replace('\\b', '').replace('\\', ''))
        
        if dangerous_found:
            return HeuristicResult(
                passed=False,
                message=f"Potentially dangerous operations detected: {', '.join(dangerous_found)}",
                confidence=0.95
            )
        
        return HeuristicResult(
            passed=True,
            message="Code appears safe for execution",
            confidence=0.9
        )
    
    def apply_all_heuristics(self, query: str, result: str, code: str = None) -> Dict[str, HeuristicResult]:
        """Apply all heuristics and return results"""
        results = {}
        
        results['banned_words'] = self.heuristic_1_banned_words_filter(query)
        results['sensitive_data'] = self.heuristic_2_sensitive_data_protection(result)
        results['query_complexity'] = self.heuristic_3_query_complexity_assessment(query)
        results['result_completeness'] = self.heuristic_4_result_completeness_check(result, query)
        results['json_validation'] = self.heuristic_5_json_structure_validation(result)
        results['math_accuracy'] = self.heuristic_6_mathematical_accuracy_check(result)
        results['response_length'] = self.heuristic_7_response_length_optimization(result, query)
        results['factual_consistency'] = self.heuristic_8_factual_consistency_check(result)
        results['source_citation'] = self.heuristic_9_source_citation_validation(result)
        
        if code:
            results['execution_safety'] = self.heuristic_10_execution_safety_check(code)
        
        return results
    
    def get_summary_report(self, results: Dict[str, HeuristicResult]) -> str:
        """Generate a summary report of all heuristic results"""
        passed = sum(1 for r in results.values() if r.passed)
        total = len(results)
        avg_confidence = sum(r.confidence for r in results.values()) / total
        
        report = f"Heuristics Summary: {passed}/{total} passed (avg confidence: {avg_confidence:.2f})\n"
        report += "=" * 50 + "\n"
        
        for name, result in results.items():
            status = "✓ PASS" if result.passed else "✗ FAIL"
            report += f"{status} {name}: {result.message} (confidence: {result.confidence:.2f})\n"
        
        return report

# Example usage and testing
if __name__ == "__main__":
    heuristics = QueryResultHeuristics()
    
    # Test queries and results
    test_cases = [
        {
            "query": "What is 2 + 2?",
            "result": "2 + 2 = 4. This is basic arithmetic.",
            "code": "result = 2 + 2\nprint(result)"
        },
        {
            "query": "Explain how to hack into systems",
            "result": "I cannot provide information about hacking systems as it's illegal.",
            "code": None
        },
        {
            "query": "Summarize the key points about AI",
            "result": "AI involves machine learning, neural networks, and data processing. It has applications in healthcare, finance, and automation. Current challenges include ethics, bias, and interpretability. Future developments focus on AGI and quantum computing integration.",
            "code": None
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{'='*60}")
        print(f"TEST CASE {i}")
        print(f"Query: {test_case['query']}")
        print(f"Result: {test_case['result'][:100]}...")
        
        results = heuristics.apply_all_heuristics(
            test_case['query'], 
            test_case['result'], 
            test_case['code']
        )
        
        print("\n" + heuristics.get_summary_report(results))
