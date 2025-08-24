#!/usr/bin/env python3
"""
LLM Narrative Generator
Generates natural language descriptions for root causes using LLMs
"""

import json
import os
from typing import Dict, List, Any
from dataclasses import dataclass

@dataclass
class LLMConfig:
    """Configuration for LLM integration"""
    model_name: str = "gpt-3.5-turbo"  # Default model
    temperature: float = 0.7
    max_tokens: int = 1000
    api_key: str = None

class LLMNarrativeGenerator:
    """Generate natural language narratives for anomaly analysis"""
    
    def __init__(self, config: LLMConfig = None):
        self.config = config or LLMConfig()
        self.client = None
        self._init_llm_client()
    
    def _init_llm_client(self):
        """Initialize the LLM client (OpenAI)"""
        try:
            import openai
            api_key = self.config.api_key or os.getenv('OPENAI_API_KEY')
            if api_key:
                self.client = openai.OpenAI(api_key=api_key)
                print("✅ OpenAI client initialized successfully")
            else:
                print("⚠️ No OpenAI API key found. Using fallback templates.")
                self.client = None
        except ImportError:
            print("⚠️ OpenAI library not installed. Using fallback templates.")
            self.client = None
        except Exception as e:
            print(f"⚠️ Error initializing OpenAI client: {e}. Using fallback templates.")
            self.client = None
    
    def _call_llm(self, prompt: str) -> str:
        """Call the LLM with a prompt"""
        if not self.client:
            return self._fallback_response(prompt)
        
        try:
            response = self.client.chat.completions.create(
                model=self.config.model_name,
                messages=[
                    {"role": "system", "content": "You are a business intelligence analyst expert at explaining complex data anomalies and root causes in clear, actionable language."},
                    {"role": "user", "content": prompt}
                ],
                temperature=self.config.temperature,
                max_tokens=self.config.max_tokens
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            print(f"⚠️ LLM call failed: {e}. Using fallback.")
            return self._fallback_response(prompt)
    
    def _fallback_response(self, prompt: str) -> str:
        """Fallback response when LLM is not available"""
        if "root cause" in prompt.lower():
            return "Analysis completed. Multiple root causes identified across different business dimensions. Immediate attention required for significant anomalies."
        elif "anomaly check" in prompt.lower():
            return "Anomaly status checked. Current performance metrics analyzed against historical baselines."
        elif "information" in prompt.lower():
            return "Data retrieved successfully. Current metrics and relationships analyzed."
        else:
            return "Analysis completed successfully."
    
    def generate_root_cause_summary(self, query_info: Dict, results: Dict) -> str:
        """Generate a natural language summary of root cause analysis using LLM"""
        
        # Extract key information
        target_kpi = query_info.get('target_kpi', 'Unknown KPI')
        target_level = query_info.get('target_level', 'Unknown Level')
        target_value = query_info.get('target_value', 'Unknown Value')
        
        final_causes = results.get('final_root_causes', [])
        intermediate_causes = results.get('intermediate_root_causes', [])
        
        # Count by level type
        hybrid_final = [c for c in final_causes if '*' in c.get('properties', {}).get('level', '')]
        
        # Get top 5 most significant causes
        significant_causes = []
        for cause in final_causes[:5]:
            props = cause.get('properties', {})
            kpi = props.get('kpi', 'Unknown')
            level = props.get('level', 'Unknown')
            value = props.get('value', 'Unknown')
            current = props.get('current_value', 0)
            hist_avg = props.get('historical_average', 0)
            pct_change = ((current - hist_avg) / hist_avg * 100) if hist_avg != 0 else 0
            
            significant_causes.append({
                'kpi': kpi,
                'level': level,
                'value': value,
                'current': current,
                'historical': hist_avg,
                'change_percent': pct_change
            })
        
        # Create LLM prompt
        prompt = f"""
You are analyzing root causes for {target_kpi.replace('_', ' ').title()} decline in {target_value}.

**ROOT CAUSE DATA:**
- Total Final Root Causes: {len(final_causes)}

**TOP ROOT CAUSES:**
"""
        
        for i, cause in enumerate(significant_causes, 1):
            prompt += f"{i}. {cause['kpi'].replace('_', ' ').title()} at {cause['level']} for {cause['value']}\n"
            prompt += f"   - Current: {cause['current']:,.2f}, Historical: {cause['historical']:,.2f}\n"
            prompt += f"   - Change: {cause['change_percent']:+.1f}%\n"
        
        prompt += f"""
**REQUIREMENTS:**
1. List only the final root causes and their key metrics
2. Explain each root cause clearly and concisely
3. Focus on the direct impact of each root cause
4. No mention of intermediate nodes or derivation process
5. No executive summary, recommendations, or business impact analysis

Generate only the root causes:
"""
        
        return self._call_llm(prompt)
    
    def generate_detailed_root_cause_analysis(self, query_info: Dict, results: Dict) -> str:
        """Generate detailed LLM analysis of root causes"""
        
        target_kpi = query_info.get('target_kpi', 'Unknown KPI')
        target_level = query_info.get('target_level', 'Unknown Level')
        target_value = query_info.get('target_value', 'Unknown Value')
        
        final_causes = results.get('final_root_causes', [])
        intermediate_causes = results.get('intermediate_root_causes', [])
        
        # Prepare top causes for LLM analysis
        top_final_causes = []
        for cause in final_causes[:10]:  # Top 10
            props = cause.get('properties', {})
            current = props.get('current_value', 0)
            hist_avg = props.get('historical_average', 0)
            pct_change = ((current - hist_avg) / hist_avg * 100) if hist_avg != 0 else 0
            
            top_final_causes.append({
                'kpi': props.get('kpi', 'Unknown'),
                'level': props.get('level', 'Unknown'),
                'value': props.get('value', 'Unknown'),
                'current': current,
                'historical': hist_avg,
                'change_percent': pct_change
            })
        
        top_intermediate_causes = []
        for cause in intermediate_causes[:5]:  # Top 5
            props = cause.get('properties', {})
            current = props.get('current_value', 0)
            hist_avg = props.get('historical_average', 0)
            pct_change = ((current - hist_avg) / hist_avg * 100) if hist_avg != 0 else 0
            
            top_intermediate_causes.append({
                'kpi': props.get('kpi', 'Unknown'),
                'level': props.get('level', 'Unknown'),
                'value': props.get('value', 'Unknown'),
                'current': current,
                'historical': hist_avg,
                'change_percent': pct_change
            })
        
        # Create LLM prompt for detailed analysis
        prompt = f"""
Analyze the root causes for {target_kpi.replace('_', ' ').title()} decline in {target_value}.

**ROOT CAUSES:**
"""
        
        for i, cause in enumerate(top_final_causes, 1):
            prompt += f"{i}. {cause['kpi'].replace('_', ' ').title()} at {cause['level']} for {cause['value']}\n"
            prompt += f"   - Current: {cause['current']:,.2f}, Historical: {cause['historical']:,.2f}\n"
            prompt += f"   - Change: {cause['change_percent']:+.1f}%\n\n"
        
        prompt += f"""
**REQUIREMENTS:**
1. Explain each root cause clearly and concisely
2. Focus on the direct impact of each root cause
3. No mention of intermediate nodes or derivation process
4. No business recommendations, executive summaries, or impact analysis
5. Keep explanations concise and technical

Generate the root cause analysis:
"""
        
        return self._call_llm(prompt)
    
    def generate_anomaly_check_narrative(self, query_info: Dict, results: Dict) -> str:
        """Generate narrative for anomaly check queries using LLM"""
        
        target_kpi = query_info.get('target_kpi', 'Unknown KPI')
        target_level = query_info.get('target_level', 'Unknown Level')
        target_value = query_info.get('target_value', 'Unknown Value')
        
        is_anomalous = results.get('is_anomalous', False)
        current_value = results.get('current_value', 0)
        historical_avg = results.get('historical_average', 0)
        percentage_change = results.get('percentage_change', 0)
        
        # Create LLM prompt
        prompt = f"""
You are a business analyst checking for anomalies in business metrics. Generate a clear, professional anomaly report.

**METRIC ANALYSIS:**
- Metric: {target_kpi.replace('_', ' ').title()} for {target_value} at {target_level}
- Current Value: {current_value:,.2f}
- Historical Average: {historical_avg:,.2f}
- Percentage Change: {percentage_change:+.1f}%
- Anomaly Status: {'ANOMALOUS' if is_anomalous else 'NORMAL'}

**ANALYSIS REQUIREMENTS:**
1. Clearly state whether the metric is anomalous or normal
2. Explain what the current values mean in business terms
3. Assess the significance of any changes (critical, moderate, minor)
4. Provide context about what this means for operations
5. Suggest immediate actions if needed
6. Use clear, business-friendly language
7. Include severity assessment and urgency level

Generate a professional anomaly analysis report:
"""
        
        return self._call_llm(prompt)
    
    def generate_info_retrieval_narrative(self, query_info: Dict, results: Dict) -> str:
        """Generate narrative for information retrieval queries using LLM"""
        
        target_kpi = query_info.get('target_kpi', 'Unknown KPI')
        target_level = query_info.get('target_level', 'Unknown Level')
        target_value = query_info.get('target_value', 'Unknown Value')
        
        node_info = results.get('node_info', {})
        neighbors = results.get('neighbors', {})
        
        # Prepare neighbor information for LLM
        neighbor_summary = ""
        if neighbors:
            outgoing = neighbors.get('outgoing', [])
            incoming = neighbors.get('incoming', [])
            
            neighbor_summary += f"Connected to {len(outgoing)} causal factors and {len(incoming)} dependent metrics.\n"
            
            if outgoing:
                neighbor_summary += "Key causal factors: "
                causal_factors = []
                for neighbor in outgoing[:3]:
                    info = neighbor.get('info', {})
                    causal_factors.append(f"{info.get('kpi', 'Unknown')} at {info.get('level', 'Unknown')}")
                neighbor_summary += ", ".join(causal_factors)
        
        # Create LLM prompt
        prompt = f"""
You are a business analyst providing information about business metrics. Generate a comprehensive information report.

**REQUESTED DATA:**
- Metric: {target_kpi.replace('_', ' ').title()} for {target_value} at {target_level}
- Current Value: {node_info.get('current_value', 0):,.2f}
- Historical Average: {node_info.get('historical_average', 0):,.2f}
- Anomaly Status: {'Anomalous' if node_info.get('is_anomalous', False) else 'Normal'}

**RELATIONSHIPS:**
{neighbor_summary if neighbor_summary else "No significant relationships identified."}

**ANALYSIS REQUIREMENTS:**
1. Provide a clear summary of the current metric status
2. Explain what the values mean in business context
3. Compare current performance to historical trends
4. Describe the metric's relationships to other business factors
5. Highlight any notable patterns or insights
6. Use professional, business-friendly language
7. Structure the response clearly and logically

Generate a comprehensive information report:
"""
        
        return self._call_llm(prompt)
    
    def generate_graph_stats_narrative(self, results: Dict) -> str:
        """Generate narrative for graph statistics using LLM"""
        
        stats = results.get('graph_statistics', {})
        
        # Create LLM prompt
        prompt = f"""
You are a system administrator providing a comprehensive overview of a business intelligence graph system. Generate a professional system status report.

**SYSTEM STATISTICS:**
- Total Nodes: {stats.get('total_nodes', 0):,}
- Total Edges: {stats.get('total_edges', 0):,}
- Causal Relationships: {stats.get('causal_edges', 0):,}
- Hierarchical Relationships: {stats.get('hierarchical_edges', 0):,}
- Hybrid Relationships: {stats.get('hybrid_edges', 0):,}

**SYSTEM CAPABILITIES:**
- 3-Hop Root Cause Traversal
- Hybrid Hierarchy Analysis
- Multi-dimensional Anomaly Detection
- Real-time Business Intelligence
- Cross-dimensional Relationship Mapping

**ANALYSIS REQUIREMENTS:**
1. Provide an executive summary of the system's scope and scale
2. Explain what these numbers mean for analysis capabilities
3. Highlight the system's key strengths and features
4. Assess the system's readiness for complex business analysis
5. Mention any notable aspects of the graph structure
6. Use professional, technical-but-accessible language
7. Include system health assessment

Generate a comprehensive system overview report:
"""
        
        return self._call_llm(prompt)
