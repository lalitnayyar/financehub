"""
Multi-Agent Router for DeepSeek LLM
Routes user queries to appropriate specialized agents
"""
import os
import logging
from typing import Dict, List, Optional
from openai import OpenAI
from dotenv import load_dotenv

from utils.constants import AGENT_SYSTEM_PROMPTS, AI_WELCOME_MESSAGE, GLOBAL_DISCLAIMER

load_dotenv()
logger = logging.getLogger(__name__)


class AgentRouter:
    """Route user queries to specialized agents"""
    
    def __init__(self):
        self.api_key = os.getenv("DEEPSEEK_API_KEY")
        self.base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        self.model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        if not self.api_key:
            logger.warning("DEEPSEEK_API_KEY not set. AI features will be disabled.")
            self.client = None
        else:
            self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        
        # Agent definitions
        self.agents = {
            "currency": {
                "name": "Currency & Markets Agent",
                "icon": "💱",
                "keywords": ["convert", "exchange", "rate", "fx", "currency", "crypto", "price", "market"],
                "system_prompt": AGENT_SYSTEM_PROMPTS["currency"]
            },
            "spending": {
                "name": "Spending Advisor Agent",
                "icon": "💳",
                "keywords": ["spend", "expense", "budget", "cost", "paid", "bought", "purchase"],
                "system_prompt": AGENT_SYSTEM_PROMPTS["spending"]
            },
            "investment": {
                "name": "Investment Analyst Agent",
                "icon": "📊",
                "keywords": ["invest", "portfolio", "stock", "bond", "roi", "return", "asset", "allocation"],
                "system_prompt": AGENT_SYSTEM_PROMPTS["investment"]
            },
            "wealth": {
                "name": "Wealth Tracker Agent",
                "icon": "📈",
                "keywords": ["net worth", "wealth", "total", "balance", "assets", "liabilities", "growth"],
                "system_prompt": AGENT_SYSTEM_PROMPTS["wealth"]
            },
            "report": {
                "name": "Report Generator Agent",
                "icon": "🧾",
                "keywords": ["report", "export", "generate", "summary", "statement", "analysis"],
                "system_prompt": AGENT_SYSTEM_PROMPTS["report"]
            }
        }
    
    def route_query(self, user_message: str) -> str:
        """
        Route user query to appropriate agent based on keywords
        
        Args:
            user_message: User's message
        
        Returns:
            Agent key
        """
        message_lower = user_message.lower()
        
        # Score each agent based on keyword matches
        scores = {}
        for agent_key, agent_info in self.agents.items():
            score = sum(1 for keyword in agent_info["keywords"] if keyword in message_lower)
            scores[agent_key] = score
        
        # Get agent with highest score
        best_agent = max(scores, key=scores.get)
        
        # If no keywords matched, default to spending agent
        if scores[best_agent] == 0:
            best_agent = "spending"
        
        logger.info(f"Routed query to {self.agents[best_agent]['name']}")
        return best_agent
    
    async def chat(
        self,
        user_message: str,
        conversation_history: Optional[List[Dict]] = None,
        agent_key: Optional[str] = None,
        tools_context: Optional[Dict] = None
    ) -> Dict:
        """
        Send message to appropriate agent and get response
        
        Args:
            user_message: User's message
            conversation_history: Previous conversation messages
            agent_key: Specific agent to use (auto-route if None)
            tools_context: Additional context from tools/database
        
        Returns:
            Response dictionary with message and metadata
        """
        if not self.client:
            return {
                "message": "AI assistant is not configured. Please set DEEPSEEK_API_KEY in your environment.",
                "agent_used": None,
                "error": True
            }
        
        # Route to appropriate agent
        if not agent_key:
            agent_key = self.route_query(user_message)
        
        agent_info = self.agents.get(agent_key, self.agents["spending"])
        
        # Build messages
        messages = [
            {
                "role": "system",
                "content": f"""{agent_info['system_prompt']}

{GLOBAL_DISCLAIMER}

You are part of MyFinanceHub, a personal finance management application.
Always be helpful, accurate, and include the disclaimer when providing financial advice.
"""
            }
        ]
        
        # Add conversation history
        if conversation_history:
            messages.extend(conversation_history[-10:])  # Last 10 messages for context
        
        # Add tools context if available
        if tools_context:
            context_str = self._format_tools_context(tools_context)
            messages.append({
                "role": "system",
                "content": f"Current user data context:\n{context_str}"
            })
        
        # Add user message
        messages.append({
            "role": "user",
            "content": user_message
        })
        
        try:
            # Call DeepSeek API
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )
            
            assistant_message = response.choices[0].message.content
            
            return {
                "message": assistant_message,
                "agent_used": agent_key,
                "agent_name": agent_info["name"],
                "agent_icon": agent_info["icon"],
                "error": False
            }
        
        except Exception as e:
            logger.error(f"Error calling DeepSeek API: {e}")
            return {
                "message": f"Sorry, I encountered an error: {str(e)}",
                "agent_used": agent_key,
                "error": True
            }
    
    def _format_tools_context(self, tools_context: Dict) -> str:
        """Format tools context for LLM"""
        lines = []
        
        if "accounts" in tools_context:
            lines.append("User Accounts:")
            for acc in tools_context["accounts"]:
                lines.append(f"  - {acc['name']}: {acc['balance']} {acc['currency_code']} ({acc['account_type']})")
        
        if "recent_transactions" in tools_context:
            lines.append("\nRecent Transactions:")
            for txn in tools_context["recent_transactions"][:5]:
                lines.append(f"  - {txn['date']}: {txn['amount']} {txn['currency_code']} - {txn['description']}")
        
        if "net_worth" in tools_context:
            lines.append(f"\nNet Worth: {tools_context['net_worth']['value']} {tools_context['net_worth']['currency']}")
        
        return "\n".join(lines)
    
    def get_welcome_message(self) -> str:
        """Get welcome message for AI assistant"""
        return AI_WELCOME_MESSAGE
    
    def list_agents(self) -> List[Dict]:
        """List all available agents"""
        return [
            {
                "key": key,
                "name": info["name"],
                "icon": info["icon"],
                "keywords": info["keywords"]
            }
            for key, info in self.agents.items()
        ]
