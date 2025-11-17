#!/usr/bin/env python3
"""
Architecture Diagram Generator for Cortex-R Agent
Creates a visual representation of the system architecture
"""

import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

def create_architecture_diagram():
    fig, ax = plt.subplots(1, 1, figsize=(16, 12))
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 12)
    ax.axis('off')
    
    # Color scheme
    colors = {
        'core': '#4A90E2',
        'modules': '#7ED321',
        'mcp': '#F5A623',
        'config': '#BD10E0',
        'flow': '#B8E986',
        'user': '#50E3C2'
    }
    
    # Title
    ax.text(8, 11.5, 'Cortex-R Agent Architecture', 
            fontsize=20, fontweight='bold', ha='center')
    
    # User Interface Layer
    user_box = FancyBboxPatch((1, 10), 14, 0.8, 
                              boxstyle="round,pad=0.1", 
                              facecolor=colors['user'], 
                              edgecolor='black', linewidth=2)
    ax.add_patch(user_box)
    ax.text(8, 10.4, 'User Interface (agent.py)', 
            fontsize=12, fontweight='bold', ha='center')
    
    # Core Components Layer
    ax.text(2, 9.2, 'CORE COMPONENTS', fontsize=14, fontweight='bold')
    
    # Agent Loop
    loop_box = FancyBboxPatch((1, 8), 3.5, 1, 
                              boxstyle="round,pad=0.1", 
                              facecolor=colors['core'], 
                              edgecolor='black')
    ax.add_patch(loop_box)
    ax.text(2.75, 8.5, 'Agent Loop\n(core/loop.py)', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Context
    context_box = FancyBboxPatch((5, 8), 3.5, 1, 
                                 boxstyle="round,pad=0.1", 
                                 facecolor=colors['core'], 
                                 edgecolor='black')
    ax.add_patch(context_box)
    ax.text(6.75, 8.5, 'Agent Context\n(core/context.py)', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Session
    session_box = FancyBboxPatch((9, 8), 3.5, 1, 
                                 boxstyle="round,pad=0.1", 
                                 facecolor=colors['core'], 
                                 edgecolor='black')
    ax.add_patch(session_box)
    ax.text(10.75, 8.5, 'Multi-MCP Session\n(core/session.py)', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Strategy
    strategy_box = FancyBboxPatch((13, 8), 2.5, 1, 
                                  boxstyle="round,pad=0.1", 
                                  facecolor=colors['core'], 
                                  edgecolor='black')
    ax.add_patch(strategy_box)
    ax.text(14.25, 8.5, 'Strategy\n(core/strategy.py)', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Processing Modules Layer
    ax.text(2, 6.7, 'PROCESSING MODULES', fontsize=14, fontweight='bold')
    
    # Perception
    perception_box = FancyBboxPatch((1, 5.5), 3, 1, 
                                    boxstyle="round,pad=0.1", 
                                    facecolor=colors['modules'], 
                                    edgecolor='black')
    ax.add_patch(perception_box)
    ax.text(2.5, 6, 'Perception\n(modules/perception.py)', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Decision
    decision_box = FancyBboxPatch((4.5, 5.5), 3, 1, 
                                  boxstyle="round,pad=0.1", 
                                  facecolor=colors['modules'], 
                                  edgecolor='black')
    ax.add_patch(decision_box)
    ax.text(6, 6, 'Decision\n(modules/decision.py)', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Action
    action_box = FancyBboxPatch((8, 5.5), 3, 1, 
                                boxstyle="round,pad=0.1", 
                                facecolor=colors['modules'], 
                                edgecolor='black')
    ax.add_patch(action_box)
    ax.text(9.5, 6, 'Action\n(modules/action.py)', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Memory
    memory_box = FancyBboxPatch((11.5, 5.5), 2, 1, 
                                boxstyle="round,pad=0.1", 
                                facecolor=colors['modules'], 
                                edgecolor='black')
    ax.add_patch(memory_box)
    ax.text(12.5, 6, 'Memory\n(modules/memory.py)', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Model Manager
    model_box = FancyBboxPatch((14, 5.5), 2, 1, 
                               boxstyle="round,pad=0.1", 
                               facecolor=colors['modules'], 
                               edgecolor='black')
    ax.add_patch(model_box)
    ax.text(15, 6, 'Model Manager\n(modules/model_manager.py)', 
            fontsize=9, ha='center', va='center', fontweight='bold')
    
    # MCP Servers Layer
    ax.text(2, 4.2, 'MCP SERVERS', fontsize=14, fontweight='bold')
    
    # Math Server
    math_box = FancyBboxPatch((1, 3), 4.5, 1, 
                              boxstyle="round,pad=0.1", 
                              facecolor=colors['mcp'], 
                              edgecolor='black')
    ax.add_patch(math_box)
    ax.text(3.25, 3.5, 'Math Server (mcp_server_1.py)\nMath ops, conversions, sandbox', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Documents Server
    docs_box = FancyBboxPatch((6, 3), 4.5, 1, 
                              boxstyle="round,pad=0.1", 
                              facecolor=colors['mcp'], 
                              edgecolor='black')
    ax.add_patch(docs_box)
    ax.text(8.25, 3.5, 'Documents Server (mcp_server_2.py)\nPDF, webpage, document search', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Web Search Server
    web_box = FancyBboxPatch((11, 3), 4.5, 1, 
                             boxstyle="round,pad=0.1", 
                             facecolor=colors['mcp'], 
                             edgecolor='black')
    ax.add_patch(web_box)
    ax.text(13.25, 3.5, 'Web Search Server (mcp_server_3.py)\nDuckDuckGo, HTML download', 
            fontsize=10, ha='center', va='center', fontweight='bold')
    
    # Configuration Layer
    ax.text(2, 1.7, 'CONFIGURATION', fontsize=14, fontweight='bold')
    
    # Profiles Config
    profiles_box = FancyBboxPatch((1, 0.5), 7, 1, 
                                  boxstyle="round,pad=0.1", 
                                  facecolor=colors['config'], 
                                  edgecolor='black')
    ax.add_patch(profiles_box)
    ax.text(4.5, 1, 'Agent Profiles (config/profiles.yaml)\nStrategy, Memory, LLM, MCP Server configs', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Models Config
    models_box = FancyBboxPatch((8.5, 0.5), 7, 1, 
                                boxstyle="round,pad=0.1", 
                                facecolor=colors['config'], 
                                edgecolor='black')
    ax.add_patch(models_box)
    ax.text(12, 1, 'Model Configuration (config/models.json)\nGemini, Ollama model definitions', 
            fontsize=10, ha='center', va='center', color='white', fontweight='bold')
    
    # Data Flow Arrows
    # User to Core
    ax.arrow(8, 10, 0, -1, head_width=0.2, head_length=0.1, fc=colors['flow'], ec=colors['flow'], linewidth=2)
    
    # Core to Modules
    ax.arrow(2.75, 8, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(6.75, 8, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(10.75, 8, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    
    # Modules to MCP
    ax.arrow(3.25, 5.5, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(8.25, 5.5, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(13.25, 5.5, 0, -1.3, head_width=0.15, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    
    # Horizontal flow between modules
    ax.arrow(4, 6, 0.4, 0, head_width=0.1, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(7.5, 6, 0.4, 0, head_width=0.1, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    ax.arrow(11, 6, 0.4, 0, head_width=0.1, head_length=0.1, fc=colors['flow'], ec=colors['flow'])
    
    # Add flow labels
    ax.text(0.5, 8.5, 'Query\nProcessing', fontsize=9, ha='center', va='center', 
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    ax.text(0.5, 6, 'Tool\nExecution', fontsize=9, ha='center', va='center',
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    ax.text(0.5, 3.5, 'External\nServices', fontsize=9, ha='center', va='center',
            bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.8))
    
    plt.tight_layout()
    plt.savefig('/Users/gowtham/Downloads/EAG/S9/architecture_diagram.png', 
                dpi=300, bbox_inches='tight', facecolor='white')
    plt.savefig('/Users/gowtham/Downloads/EAG/S9/architecture_diagram.pdf', 
                bbox_inches='tight', facecolor='white')
    plt.close()
    
    print("Architecture diagram saved as:")
    print("- architecture_diagram.png")
    print("- architecture_diagram.pdf")

if __name__ == "__main__":
    create_architecture_diagram()
