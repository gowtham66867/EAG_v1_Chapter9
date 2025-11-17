#!/usr/bin/env python3
"""
Historical Conversation Indexer for Cortex-R Agent
Intelligently indexes and provides searchable access to past conversations
"""

import json
import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path
import hashlib
import re

@dataclass
class ConversationEntry:
    """Single conversation entry"""
    timestamp: float
    session_id: str
    user_query: str
    agent_response: str
    tools_used: List[str]
    success: bool
    step_count: int
    tags: List[str]
    embedding_vector: Optional[List[float]] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ConversationEntry':
        return cls(**data)

class ConversationIndexer:
    """Indexes and searches historical conversations"""
    
    def __init__(self, storage_path: str = "memory/historical_conversations.json"):
        self.storage_path = Path(storage_path)
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.conversations: List[ConversationEntry] = []
        self.load_conversations()
        
        # Simple keyword-based search index
        self.keyword_index: Dict[str, List[int]] = {}
        self.build_keyword_index()
    
    def load_conversations(self):
        """Load existing conversations from storage"""
        if self.storage_path.exists():
            try:
                with open(self.storage_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.conversations = [ConversationEntry.from_dict(entry) for entry in data]
                print(f"Loaded {len(self.conversations)} historical conversations")
            except Exception as e:
                print(f"Error loading conversations: {e}")
                self.conversations = []
        else:
            self.conversations = []
    
    def save_conversations(self):
        """Save conversations to storage"""
        try:
            with open(self.storage_path, 'w', encoding='utf-8') as f:
                json.dump([conv.to_dict() for conv in self.conversations], f, indent=2, ensure_ascii=False)
            print(f"Saved {len(self.conversations)} conversations to {self.storage_path}")
        except Exception as e:
            print(f"Error saving conversations: {e}")
    
    def add_conversation(self, 
                        session_id: str,
                        user_query: str, 
                        agent_response: str,
                        tools_used: List[str] = None,
                        success: bool = True,
                        step_count: int = 1,
                        tags: List[str] = None) -> ConversationEntry:
        """Add a new conversation entry"""
        
        entry = ConversationEntry(
            timestamp=time.time(),
            session_id=session_id,
            user_query=user_query,
            agent_response=agent_response,
            tools_used=tools_used or [],
            success=success,
            step_count=step_count,
            tags=tags or []
        )
        
        # Auto-generate tags based on content
        entry.tags.extend(self._extract_auto_tags(user_query, agent_response, tools_used or []))
        
        self.conversations.append(entry)
        self._update_keyword_index(len(self.conversations) - 1, entry)
        self.save_conversations()
        
        return entry
    
    def _extract_auto_tags(self, query: str, response: str, tools: List[str]) -> List[str]:
        """Extract automatic tags from conversation content"""
        tags = []
        
        # Tool-based tags
        tags.extend([f"tool:{tool}" for tool in tools])
        
        # Query type tags
        query_lower = query.lower()
        if any(word in query_lower for word in ['calculate', 'compute', 'math']):
            tags.append('type:math')
        if any(word in query_lower for word in ['search', 'find', 'lookup']):
            tags.append('type:search')
        if any(word in query_lower for word in ['explain', 'what is', 'how does']):
            tags.append('type:explanation')
        if any(word in query_lower for word in ['summarize', 'summary']):
            tags.append('type:summary')
        
        # Domain tags based on keywords
        domains = {
            'finance': ['money', 'price', 'cost', 'payment', 'financial', 'investment'],
            'technology': ['software', 'code', 'programming', 'computer', 'tech'],
            'science': ['research', 'study', 'experiment', 'scientific', 'analysis'],
            'education': ['learn', 'teach', 'course', 'education', 'training'],
            'business': ['company', 'business', 'market', 'sales', 'revenue']
        }
        
        content = (query + " " + response).lower()
        for domain, keywords in domains.items():
            if any(keyword in content for keyword in keywords):
                tags.append(f'domain:{domain}')
        
        return list(set(tags))  # Remove duplicates
    
    def build_keyword_index(self):
        """Build keyword search index"""
        self.keyword_index = {}
        
        for i, conv in enumerate(self.conversations):
            self._update_keyword_index(i, conv)
    
    def _update_keyword_index(self, index: int, conv: ConversationEntry):
        """Update keyword index for a single conversation"""
        # Extract keywords from query and response
        text = f"{conv.user_query} {conv.agent_response}".lower()
        words = re.findall(r'\b\w{3,}\b', text)  # Words with 3+ characters
        
        for word in set(words):  # Remove duplicates
            if word not in self.keyword_index:
                self.keyword_index[word] = []
            if index not in self.keyword_index[word]:
                self.keyword_index[word].append(index)
    
    def search_conversations(self, 
                           query: str, 
                           limit: int = 10,
                           time_range_days: Optional[int] = None,
                           tags: Optional[List[str]] = None,
                           tools_used: Optional[List[str]] = None) -> List[Tuple[ConversationEntry, float]]:
        """Search conversations with ranking"""
        
        results = []
        current_time = time.time()
        
        # Time filter
        if time_range_days:
            cutoff_time = current_time - (time_range_days * 24 * 3600)
        else:
            cutoff_time = 0
        
        query_words = set(re.findall(r'\b\w{3,}\b', query.lower()))
        
        for i, conv in enumerate(self.conversations):
            # Apply filters
            if conv.timestamp < cutoff_time:
                continue
            
            if tags and not any(tag in conv.tags for tag in tags):
                continue
            
            if tools_used and not any(tool in conv.tools_used for tool in tools_used):
                continue
            
            # Calculate relevance score
            score = self._calculate_relevance_score(conv, query_words)
            
            if score > 0:
                results.append((conv, score))
        
        # Sort by relevance score (descending)
        results.sort(key=lambda x: x[1], reverse=True)
        
        return results[:limit]
    
    def _calculate_relevance_score(self, conv: ConversationEntry, query_words: set) -> float:
        """Calculate relevance score for a conversation"""
        score = 0.0
        
        # Text content matching
        conv_text = f"{conv.user_query} {conv.agent_response}".lower()
        conv_words = set(re.findall(r'\b\w{3,}\b', conv_text))
        
        # Keyword overlap score
        overlap = len(query_words.intersection(conv_words))
        if overlap > 0:
            score += overlap / len(query_words) * 10
        
        # Exact phrase matching (higher weight)
        for word in query_words:
            if word in conv_text:
                score += 2
        
        # Success bonus
        if conv.success:
            score += 1
        
        # Recency bonus (more recent conversations get higher scores)
        days_old = (time.time() - conv.timestamp) / (24 * 3600)
        recency_bonus = max(0, 5 - days_old * 0.1)  # Decreases over time
        score += recency_bonus
        
        # Step count penalty (simpler solutions preferred)
        score -= conv.step_count * 0.5
        
        return score
    
    def get_conversation_by_session(self, session_id: str) -> List[ConversationEntry]:
        """Get all conversations from a specific session"""
        return [conv for conv in self.conversations if conv.session_id == session_id]
    
    def get_recent_conversations(self, limit: int = 10) -> List[ConversationEntry]:
        """Get most recent conversations"""
        sorted_convs = sorted(self.conversations, key=lambda x: x.timestamp, reverse=True)
        return sorted_convs[:limit]
    
    def get_successful_patterns(self, tool_name: str = None) -> List[ConversationEntry]:
        """Get successful conversation patterns for learning"""
        successful = [conv for conv in self.conversations if conv.success]
        
        if tool_name:
            successful = [conv for conv in successful if tool_name in conv.tools_used]
        
        # Sort by success and recency
        successful.sort(key=lambda x: (x.success, x.timestamp), reverse=True)
        return successful
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        if not self.conversations:
            return {"total": 0}
        
        total = len(self.conversations)
        successful = sum(1 for conv in self.conversations if conv.success)
        
        # Tool usage stats
        tool_usage = {}
        for conv in self.conversations:
            for tool in conv.tools_used:
                tool_usage[tool] = tool_usage.get(tool, 0) + 1
        
        # Tag stats
        tag_usage = {}
        for conv in self.conversations:
            for tag in conv.tags:
                tag_usage[tag] = tag_usage.get(tag, 0) + 1
        
        # Time range
        timestamps = [conv.timestamp for conv in self.conversations]
        oldest = datetime.fromtimestamp(min(timestamps))
        newest = datetime.fromtimestamp(max(timestamps))
        
        return {
            "total_conversations": total,
            "successful_conversations": successful,
            "success_rate": successful / total * 100,
            "most_used_tools": sorted(tool_usage.items(), key=lambda x: x[1], reverse=True)[:5],
            "most_common_tags": sorted(tag_usage.items(), key=lambda x: x[1], reverse=True)[:10],
            "date_range": {
                "oldest": oldest.isoformat(),
                "newest": newest.isoformat(),
                "span_days": (newest - oldest).days
            },
            "average_steps": sum(conv.step_count for conv in self.conversations) / total
        }
    
    def export_for_training(self, output_path: str = "training_data.jsonl"):
        """Export conversations in format suitable for model training"""
        with open(output_path, 'w', encoding='utf-8') as f:
            for conv in self.conversations:
                if conv.success:  # Only export successful conversations
                    training_example = {
                        "input": conv.user_query,
                        "output": conv.agent_response,
                        "tools": conv.tools_used,
                        "metadata": {
                            "timestamp": conv.timestamp,
                            "steps": conv.step_count,
                            "tags": conv.tags
                        }
                    }
                    f.write(json.dumps(training_example, ensure_ascii=False) + '\n')
        
        print(f"Exported {sum(1 for c in self.conversations if c.success)} successful conversations to {output_path}")

def create_sample_conversations():
    """Create sample historical conversations for testing"""
    indexer = ConversationIndexer()
    
    sample_conversations = [
        {
            "session_id": "2024/11/13/session-1699875600-abc123",
            "user_query": "Find the ASCII values of characters in INDIA and then return sum of exponentials of those values.",
            "agent_response": "FINAL_ANSWER: The ASCII values are I=73, N=78, D=68, I=73, A=65. The sum of exponentials is approximately 1.23e+31 + 1.52e+33 + 2.98e+29 + 1.23e+31 + 1.20e+28 = 1.64e+33",
            "tools_used": ["strings_to_chars_to_int", "int_list_to_exponential_sum"],
            "success": True,
            "step_count": 2,
            "tags": ["math", "string_processing"]
        },
        {
            "session_id": "2024/11/13/session-1699875700-def456",
            "user_query": "How much Anmol singh paid for his DLF apartment via Capbridge?",
            "agent_response": "FINAL_ANSWER: Based on the document search, Anmol Singh paid ₹2.5 crores for his DLF apartment through Capbridge financing.",
            "tools_used": ["search_stored_documents"],
            "success": True,
            "step_count": 1,
            "tags": ["document_search", "real_estate", "finance"]
        },
        {
            "session_id": "2024/11/13/session-1699875800-ghi789",
            "user_query": "What do you know about Don Tapscott and Anthony Williams?",
            "agent_response": "FINAL_ANSWER: Don Tapscott and Anthony Williams are co-authors of 'Wikinomics' and 'Macrowikinomics'. They are experts in digital transformation and collaborative innovation.",
            "tools_used": ["duckduckgo_search_results"],
            "success": True,
            "step_count": 1,
            "tags": ["research", "authors", "business"]
        },
        {
            "session_id": "2024/11/13/session-1699875900-jkl012",
            "user_query": "Summarize this page: https://theschoolof.ai/",
            "agent_response": "FINAL_ANSWER: The School of AI is an educational platform focused on artificial intelligence and machine learning education, offering courses and resources for AI practitioners.",
            "tools_used": ["convert_webpage_url_into_markdown"],
            "success": True,
            "step_count": 1,
            "tags": ["web_scraping", "education", "ai"]
        },
        {
            "session_id": "2024/11/13/session-1699876000-mno345",
            "user_query": "What is the relationship between Gensol and Go-Auto?",
            "agent_response": "FURTHER_PROCESSING_REQUIRED: Found information about both companies but need to analyze their business relationship and partnerships.",
            "tools_used": ["search_stored_documents", "duckduckgo_search_results"],
            "success": False,
            "step_count": 2,
            "tags": ["business_research", "incomplete"]
        }
    ]
    
    for conv_data in sample_conversations:
        indexer.add_conversation(**conv_data)
    
    return indexer

# Integration with the main agent
def integrate_with_agent_context():
    """Show how to integrate with AgentContext"""
    code_snippet = '''
# In core/context.py - Add to AgentContext class:

from historical_conversation_indexer import ConversationIndexer

class AgentContext:
    def __init__(self, ...):
        # ... existing code ...
        self.conversation_indexer = ConversationIndexer()
    
    def log_conversation_completion(self, final_answer: str, tools_used: List[str], success: bool):
        """Log completed conversation to historical index"""
        self.conversation_indexer.add_conversation(
            session_id=self.session_id,
            user_query=self.user_input,
            agent_response=final_answer,
            tools_used=tools_used,
            success=success,
            step_count=self.step
        )
    
    def get_relevant_history(self, query: str, limit: int = 5) -> List[ConversationEntry]:
        """Get relevant historical conversations for context"""
        results = self.conversation_indexer.search_conversations(query, limit=limit)
        return [conv for conv, score in results]
'''
    
    print("Integration code for AgentContext:")
    print(code_snippet)

if __name__ == "__main__":
    print("Creating sample historical conversation index...")
    indexer = create_sample_conversations()
    
    print(f"\nConversation Statistics:")
    stats = indexer.get_statistics()
    for key, value in stats.items():
        print(f"  {key}: {value}")
    
    print(f"\nTesting search functionality:")
    
    # Test searches
    test_queries = [
        "ASCII values and exponentials",
        "DLF apartment payment",
        "Don Tapscott",
        "AI education"
    ]
    
    for query in test_queries:
        print(f"\nSearch: '{query}'")
        results = indexer.search_conversations(query, limit=3)
        for i, (conv, score) in enumerate(results, 1):
            print(f"  {i}. Score: {score:.2f} - {conv.user_query[:60]}...")
    
    print(f"\nExporting training data...")
    indexer.export_for_training("historical_conversation_training.jsonl")
    
    print(f"\nIntegration example:")
    integrate_with_agent_context()
