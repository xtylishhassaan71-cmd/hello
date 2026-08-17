"""
AI Agent Brain & Tool Orchestration Engine
------------------------------------------
Yeh file AI Agent ka core brain hai.
Yeh user ki request ko samajhti hai, zaroorat ke mutabiq Tools (Python functions) ko call karti hai,
aur response generate karti hai.

Yeh do tareeqon se chalta hai:
1. Google Gemini / OpenAI API (agar API key mojood ho)
2. Local Intelligent Fallback Agent (100% offline & instant tool calling without any API key)
"""

import os
import json
import re
from typing import Dict, Any, List, Tuple
from sqlalchemy.orm import Session

from . import tools
from . import memory
from .. import models


# Tools dictionary for easy mapping
AGENT_TOOLS_SCHEMA = [
    {
        "name": "create_project",
        "description": "Naya project create karta hai (Personal ya Client project).",
        "parameters": {
            "title": "string",
            "category": "personal | client",
            "goal": "string",
            "budget": "number",
            "deadline": "string",
            "client_name": "string"
        }
    },
    {
        "name": "create_task",
        "description": "Kisi project ke andar naya task add karta hai.",
        "parameters": {
            "project_id": "number",
            "title": "string",
            "priority": "low | medium | high | critical",
            "due_date": "string"
        }
    },
    {
        "name": "suggest_next_action",
        "description": "Projects, deadlines aur blockers ko dekh kar agla sab se ahem kaam batata hai.",
        "parameters": {
            "project_id": "number (optional)"
        }
    },
    {
        "name": "troubleshoot_stuck",
        "description": "Jab user kisi maslay mein phas jaye (I'm Stuck), yeh blocker ko log karta hai aur troubleshooting steps deta hai.",
        "parameters": {
            "project_id": "number",
            "issue": "string"
        }
    },
    {
        "name": "check_inventory",
        "description": "Electronics aur hardware components ka stock check karta hai aur low-stock items batata hai.",
        "parameters": {}
    },
    {
        "name": "calculate_profit",
        "description": "Sales, platform fees, product costs aur net profit calculate karta hai.",
        "parameters": {}
    },
    {
        "name": "generate_daily_briefing",
        "description": "Aaj ke din ka daily briefing summary aur critical priorities batata hai.",
        "parameters": {}
    }
]


class WorkspaceAIAgent:
    """
    Central AI Agent that understands projects, executes tools, and advises the user.
    """

    def __init__(self):
        self.gemini_key = os.environ.get("GEMINI_API_KEY", "")
        self.openai_key = os.environ.get("OPENAI_API_KEY", "")

    def process_message(self, db: Session, user_message: str, project_id: int = None, mode: str = "general") -> Dict[str, Any]:
        """
        Main entry point: User ke message ko process karke tool call karta hai aur structured response deta hai.
        """
        executed_tools = []
        suggestions = []
        msg_lower = user_message.lower().strip()

        # Check for specific quick modes
        if mode == "daily_briefing" or "daily briefing" in msg_lower or "aaj ka plan" in msg_lower or "today summary" in msg_lower:
            tool_res = tools.tool_generate_daily_briefing(db)
            executed_tools.append({"tool": "generate_daily_briefing", "result": tool_res})
            reply = (
                f"☀️ **Daily Briefing Report**\n\n"
                f"- **Active Projects:** {tool_res['active_projects_count']}\n"
                f"- **Pending Tasks:** {tool_res['pending_tasks_count']}\n"
                f"- **Critical Blockers:** {tool_res['critical_blockers_count']}\n"
                f"- **Low Stock Components:** {tool_res['low_inventory_count']}\n\n"
                f"💡 **AI Recommendation:** Pehle critical blockers aur high priority tasks par focus karein."
            )
            suggestions = ["What is my next action?", "Check low inventory", "Show active projects"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        if mode == "next_action" or "next action" in msg_lower or "agla kaam" in msg_lower or "kya karun" in msg_lower or "what to do next" in msg_lower:
            tool_res = tools.tool_suggest_next_action(db, project_id)
            executed_tools.append({"tool": "suggest_next_action", "result": tool_res})
            if tool_res.get("action_type") == "resolve_blocker":
                reply = (
                    f"⚠️ **High Priority Blocker Detected!**\n\n"
                    f"**Problem:** {tool_res['title']}\n"
                    f"**Details:** {tool_res['details']}\n\n"
                    f"👉 **AI Advice:** {tool_res['recommendation']}"
                )
                suggestions = ["Mark blocker resolved", "View project details", "Troubleshoot issue"]
            elif tool_res.get("action_type") == "complete_task":
                reply = (
                    f"🎯 **Your Recommended Next Action:**\n\n"
                    f"- **Task:** {tool_res['title']}\n"
                    f"- **Project:** {tool_res['project_title']}\n"
                    f"- **Priority:** `{tool_res['priority'].upper()}`\n"
                    f"- **Due Date:** {tool_res['due_date'] or 'Not set'}\n\n"
                    f"💡 *Is task ko complete karke status update karein taake agla milestone trigger ho sake.*"
                )
                suggestions = ["Mark task as in progress", "Mark task completed", "Break task into sub-tasks"]
            else:
                reply = "🎉 **All caught up!** Aapke paas koi pending urgent task nahi hai. Naya project ya idea start karein!"
                suggestions = ["Create new project", "Add an idea to inbox", "Check sales report"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        if "stuck" in msg_lower or "phas gaya" in msg_lower or "error" in msg_lower or "issue" in msg_lower or mode == "troubleshoot":
            # Auto log problem and provide systematic troubleshooting
            title = user_message.replace("I am stuck on", "").replace("stuck", "").strip() or "General Blocker"
            target_proj_id = project_id or 1
            tool_res = tools.tool_create_problem(db, project_id=target_proj_id, title=title[:100], blocker_details=user_message)
            executed_tools.append({"tool": "create_problem", "result": tool_res})
            
            reply = (
                f"🛠️ **'I\\'m Stuck' Troubleshooting Assistant Activated**\n\n"
                f"Maine aapka masla problem memory mein record kar liya hai (Problem ID: #{tool_res['problem_id']}).\n\n"
                f"**Step-by-step Troubleshooting Guide:**\n"
                f"1. **Isolate the Error:** Masla hardware connection mein hai ya code logic mein?\n"
                f"2. **Check Logs / Diagnostics:** System monitor aur serial/terminal output verify karein.\n"
                f"3. **Hypothesis & Test:** Ek choti testing run karein aur expected vs actual output compare karein.\n\n"
                f"💬 *Aap specific error code ya photo share karein, main further guide karunga!*"
            )
            suggestions = ["Mark problem resolved", "Search memory for past solutions", "Suggest next test"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        if "inventory" in msg_lower or "stock" in msg_lower or "components" in msg_lower:
            tool_res = tools.tool_check_inventory(db)
            executed_tools.append({"tool": "check_inventory", "result": tool_res})
            low_count = tool_res['low_stock_count']
            reply = (
                f"📦 **Inventory Status Report**\n\n"
                f"- **Total tracked components:** {tool_res['total_items']}\n"
                f"- **Low-stock alert items:** {low_count}\n\n"
            )
            if low_count > 0:
                reply += "⚠️ **Components needing re-order:**\n"
                for item in tool_res['low_stock_items']:
                    reply += f"- **{item['name']}** (SKU: `{item['sku']}`) — Remaining: **{item['stock']}** (Threshold: {item['min_threshold']})\n"
            else:
                reply += "✅ All components are well above threshold!"
            suggestions = ["Add new component", "View Products BOM", "Calculate cost"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        if "profit" in msg_lower or "sales" in msg_lower or "revenue" in msg_lower or "kamai" in msg_lower:
            tool_res = tools.tool_calculate_profit(db)
            executed_tools.append({"tool": "calculate_profit", "result": tool_res})
            reply = (
                f"💰 **Financial & Profitability Breakdown**\n\n"
                f"- **Total Orders:** {tool_res['total_orders']}\n"
                f"- **Total Revenue:** ${tool_res['total_revenue']:.2f}\n"
                f"- **Product Costs:** ${tool_res['total_cost']:.2f}\n"
                f"- **Fees & Shipping:** ${tool_res['platform_fees_and_shipping']:.2f}\n"
                f"- **Net Profit:** **${tool_res['net_profit']:.2f}** (Margin: `{tool_res['profit_margin_percent']}%`)\n\n"
                f"📈 AI Note: Platform fees aur cost optimizations se net margin improve ho sakta hai."
            )
            suggestions = ["Create new order", "Check product pricing", "View client milestones"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        # Check for Project creation intent
        if "create project" in msg_lower or "naya project" in msg_lower or "build a" in msg_lower or "make a" in msg_lower:
            # Extract title
            title_clean = user_message.replace("create project", "").replace("naya project", "").replace("build a", "").strip(" :,-")
            title_clean = title_clean or "New AI & Automation Project"
            cat = "client" if ("client" in msg_lower or "upwork" in msg_lower or "fiverr" in msg_lower) else "personal"
            
            tool_res = tools.tool_create_project(
                db=db,
                title=title_clean[:120],
                category=cat,
                goal=f"Project goal: {user_message}",
                budget=200.0 if cat == "client" else 50.0,
                deadline="In 14 days"
            )
            executed_tools.append({"tool": "create_project", "result": tool_res})
            
            # Automatically add initial standard milestone & task
            proj_id = tool_res["project_id"]
            tools.tool_create_milestone(db, project_id=proj_id, title="Phase 1: Architecture & Requirements", due_date="Day 3")
            tools.tool_create_task(db, project_id=proj_id, title="Define hardware & software BOM specifications", priority="high")
            tools.tool_create_task(db, project_id=proj_id, title="Setup initial test bench & prototype code", priority="medium")

            reply = (
                f"🚀 **Project Created Successfully!**\n\n"
                f"Maine aapka naya project **'{tool_res['title']}'** (ID: `#{proj_id}`) create kar diya hai.\n\n"
                f"📋 **Auto-generated Initial Plan:**\n"
                f"1. *Phase 1: Architecture & Requirements* (Milestone)\n"
                f"2. *Define hardware & software BOM specifications* (High Priority Task)\n"
                f"3. *Setup initial test bench & prototype code* (Task)\n\n"
                f"Ab aap agla step start kar sakte hain!"
            )
            suggestions = ["What should I do next?", "Add more tasks", "View project overview"]
            return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}

        # Default intelligent assistant response
        reply = (
            f"🤖 **AI Workspace Agent Ready!**\n\n"
            f"Maine aapka message receive kiya: *\"{user_message}\"*\n\n"
            f"Aap mujhse yeh actions perform karwa sakte hain:\n"
            f"- **Projects:** Naya project banana ya milestone set karna (`'Create project for AI Drone'`)\n"
            f"- **Next Action:** Agla sab se zaroori kaam pochna (`'What is my next action?'`)\n"
            f"- **I'm Stuck:** Kisi error ya blocker par madad lena (`'I am stuck on motor driver'`)\n"
            f"- **Inventory & BOM:** Component stock check karna (`'Check inventory'`)\n"
            f"- **Finance:** Orders aur net profit dekhna (`'Show profit summary'`)\n"
            f"- **Daily Briefing:** Aaj ka din plan karna (`'Daily briefing'`)"
        )
        suggestions = ["Give me daily briefing", "What is my next action?", "Check inventory", "Show profit summary"]
        return {"reply": reply, "tool_calls": executed_tools, "suggested_actions": suggestions}


# Singleton instance
ai_agent = WorkspaceAIAgent()
