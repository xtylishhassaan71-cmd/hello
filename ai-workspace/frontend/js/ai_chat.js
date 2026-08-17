/**
 * AI Assistant Chat & Tool Orchestration Controller
 * --------------------------------------------------
 * Handles user interactions with the AI Agent, executing backend tools,
 * and displaying conversational answers with visual tool execution logs.
 */

class AIChatController {
  constructor() {
    this.drawer = document.getElementById("ai-drawer");
    this.messagesContainer = document.getElementById("ai-messages");
    this.chatForm = document.getElementById("ai-chat-form");
    this.chatInput = document.getElementById("ai-chat-input");
    this.toggleBtn = document.getElementById("btn-toggle-ai-chat");
    this.closeBtn = document.getElementById("btn-close-ai-drawer");
    this.chips = document.querySelectorAll(".chip");

    // Quick AI Header buttons
    this.btnBriefing = document.getElementById("btn-quick-briefing");
    this.btnNextAction = document.getElementById("btn-quick-next-action");
    this.btnStuck = document.getElementById("btn-quick-stuck");

    this.initEvents();
  }

  initEvents() {
    // Drawer open/close
    this.toggleBtn?.addEventListener("click", () => this.toggleDrawer());
    this.closeBtn?.addEventListener("click", () => this.closeDrawer());

    // Form submit
    this.chatForm?.addEventListener("submit", (e) => {
      e.preventDefault();
      const text = this.chatInput.value.trim();
      if (text) {
        this.sendMessage(text);
        this.chatInput.value = "";
      }
    });

    // Chips click
    this.chips.forEach(chip => {
      chip.addEventListener("click", () => {
        const prompt = chip.getAttribute("data-prompt");
        this.openDrawer();
        this.sendMessage(prompt);
      });
    });

    // Quick Action Header Buttons
    this.btnBriefing?.addEventListener("click", () => {
      this.openDrawer();
      this.sendMessage("Give me today's daily briefing", "daily_briefing");
    });

    this.btnNextAction?.addEventListener("click", () => {
      this.openDrawer();
      this.sendMessage("What is my next highest priority action?", "next_action");
    });

    this.btnStuck?.addEventListener("click", () => {
      this.openDrawer();
      this.sendMessage("I'm stuck on an issue and need troubleshooting advice", "troubleshoot");
    });
  }

  openDrawer() {
    this.drawer?.classList.add("open");
  }

  closeDrawer() {
    this.drawer?.classList.remove("open");
  }

  toggleDrawer() {
    this.drawer?.classList.toggle("open");
  }

  appendMessage(role, text, toolCalls = []) {
    const bubble = document.createElement("div");
    bubble.className = `message-bubble ${role}`;

    let toolHtml = "";
    if (toolCalls && toolCalls.length > 0) {
      toolCalls.forEach(t => {
        toolHtml += `<div class="tool-badge">⚡ Executed Tool: <strong>${t.tool}()</strong></div>`;
      });
    }

    // Convert markdown basic formatting (bold, newlines, lists)
    let formatted = text
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
      .replace(/\*(.*?)\*/g, '<em>$1</em>')
      .replace(/`(.*?)`/g, '<code>$1</code>')
      .replace(/\n/g, '<br>');

    bubble.innerHTML = `
      <div class="msg-content">
        ${toolHtml}
        <div>${formatted}</div>
      </div>
    `;

    this.messagesContainer.appendChild(bubble);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

    if (typeof gsap !== "undefined") {
      gsap.fromTo(bubble, 
        { y: 15, opacity: 0, scale: 0.95 }, 
        { y: 0, opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.4)" }
      );
    }
  }

  async sendMessage(messageText, mode = "general") {
    // 1. Add User Message
    this.appendMessage("user", messageText);

    // 2. Show typing indicator
    const loadingBubble = document.createElement("div");
    loadingBubble.className = "message-bubble assistant loading";
    loadingBubble.innerHTML = `<div class="msg-content"><em>AI Agent is reasoning and executing tools...</em></div>`;
    this.messagesContainer.appendChild(loadingBubble);
    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;

    try {
      const response = await fetch("/api/ai/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          message: messageText,
          mode: mode
        })
      });

      const data = await response.json();
      loadingBubble.remove();

      this.appendMessage("assistant", data.reply, data.tool_calls);

      // Trigger workspace data refresh in case AI modified projects or tasks
      if (window.workspaceApp && data.tool_calls && data.tool_calls.length > 0) {
        window.workspaceApp.refreshCurrentView();
        window.workspaceApp.updateStatsBadges();
      }

    } catch (err) {
      loadingBubble.remove();
      this.appendMessage("assistant", `❌ Error connecting to AI Agent: ${err.message}`);
    }
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.aiChat = new AIChatController();
});
