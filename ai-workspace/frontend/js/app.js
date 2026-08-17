/**
 * Main Application & View Router Controller
 * ------------------------------------------
 * Handles dynamic tab rendering, API data synchronization, modals, and system metrics.
 */

class WorkspaceApp {
  constructor() {
    this.currentView = "dashboard";
    this.viewport = document.getElementById("content-viewport");
    this.viewTitle = document.getElementById("view-title");
    this.viewSubtitle = document.getElementById("view-subtitle");
    this.modalOverlay = document.getElementById("modal-overlay");
    this.modalTitle = document.getElementById("modal-title");
    this.modalBody = document.getElementById("modal-body");
    this.closeModalBtn = document.getElementById("btn-close-modal");
    this.sidebar = document.querySelector(".sidebar");
    this.sidebarOverlay = document.getElementById("sidebar-overlay");

    this.initNavigation();
    this.initModal();
    this.initMobileMenu();
    this.initGSAPPageAnimations();
    this.startSystemMetricsPolling();
    this.loadView("dashboard");
    this.updateStatsBadges();
  }

  // ==========================================
  // MOBILE HAMBURGER MENU
  // ==========================================
  initMobileMenu() {
    const hamburgerBtn = document.getElementById("btn-hamburger");
    const overlay = this.sidebarOverlay;
    const sidebar = this.sidebar;

    const openSidebar = () => {
      sidebar.classList.add("open");
      overlay.classList.add("active");
      document.body.style.overflow = "hidden";
    };

    const closeSidebar = () => {
      sidebar.classList.remove("open");
      overlay.classList.remove("active");
      document.body.style.overflow = "";
    };

    if (hamburgerBtn) {
      hamburgerBtn.addEventListener("click", () => {
        if (sidebar.classList.contains("open")) {
          closeSidebar();
        } else {
          openSidebar();
        }
      });
    }

    if (overlay) {
      overlay.addEventListener("click", closeSidebar);
    }

    // Close sidebar when a nav item is clicked on mobile
    document.querySelectorAll(".nav-item").forEach(item => {
      item.addEventListener("click", () => {
        if (window.innerWidth <= 860) {
          closeSidebar();
        }
      });
    });

    // Handle window resize — close sidebar if resized to desktop
    window.addEventListener("resize", () => {
      if (window.innerWidth > 860) {
        closeSidebar();
      }
    });
  }

  // ==========================================
  // GSAP FLUID ANIMATIONS (Optimized for 60 FPS)
  // ==========================================
  initGSAPPageAnimations() {
    if (typeof gsap === "undefined") return;

    // 1. Subtle background ambient drift (lightweight, zero lag)
    gsap.to(".orb-purple", { x: 30, y: -25, duration: 12, repeat: -1, yoyo: true, ease: "sine.inOut" });
    gsap.to(".orb-indigo", { x: -35, y: 25, duration: 15, repeat: -1, yoyo: true, ease: "sine.inOut" });
    gsap.to(".orb-cyan", { x: 25, y: 30, duration: 14, repeat: -1, yoyo: true, ease: "sine.inOut" });

    // 2. Initial Page Entrance Timeline
    const tl = gsap.timeline({ defaults: { ease: "power2.out" } });
    tl.from(".sidebar", { x: -50, opacity: 0, duration: 0.5, clearProps: "transform" })
      .from(".nav-item", { x: -15, opacity: 0, stagger: 0.025, duration: 0.35, clearProps: "transform,opacity" }, "-=0.3")
      .from(".top-header", { y: -25, opacity: 0, duration: 0.4, clearProps: "transform,opacity" }, "-=0.3")
      .from(".quick-ai-btn, #btn-toggle-ai-chat", { scale: 0.9, opacity: 0, stagger: 0.05, duration: 0.35, ease: "back.out(1.5)", clearProps: "transform,opacity" }, "-=0.2");
  }

  animateViewEntrance() {
    if (typeof gsap === "undefined") return;

    // Smooth header title change
    gsap.fromTo("#view-title, #view-subtitle", 
      { y: -8, opacity: 0 }, 
      { y: 0, opacity: 1, duration: 0.25, ease: "power2.out", clearProps: "transform" }
    );

    // Staggered Stat Cards pop-in
    if (document.querySelectorAll(".stat-card").length > 0) {
      gsap.fromTo(".stat-card", 
        { y: 20, opacity: 0, scale: 0.96 }, 
        { y: 0, opacity: 1, scale: 1, stagger: 0.05, duration: 0.35, ease: "back.out(1.4)", clearProps: "transform" }
      );
    }

    // Panel Cards & Sections smooth slide-up
    if (document.querySelectorAll(".panel-card").length > 0) {
      gsap.fromTo(".panel-card", 
        { y: 25, opacity: 0 }, 
        { y: 0, opacity: 1, stagger: 0.06, duration: 0.35, delay: 0.02, ease: "power2.out", clearProps: "transform" }
      );
    }

    // Data Table Rows cascade
    if (document.querySelectorAll(".data-table tbody tr").length > 0) {
      gsap.fromTo(".data-table tbody tr", 
        { y: 10, opacity: 0 }, 
        { y: 0, opacity: 1, stagger: 0.02, duration: 0.25, delay: 0.05, ease: "power2.out", clearProps: "transform" }
      );
    }
  }

  initNavigation() {
    document.querySelectorAll(".nav-item").forEach(item => {
      item.addEventListener("click", () => {
        document.querySelectorAll(".nav-item").forEach(el => el.classList.remove("active"));
        item.classList.add("active");
        const view = item.getAttribute("data-view");
        this.loadView(view);
      });
    });
  }

  initModal() {
    this.closeModalBtn?.addEventListener("click", () => this.closeModal());
    this.modalOverlay?.addEventListener("click", (e) => {
      if (e.target === this.modalOverlay) this.closeModal();
    });
  }

  openModal(title, htmlContent) {
    this.modalTitle.innerText = title;
    this.modalBody.innerHTML = htmlContent;
    this.modalOverlay.classList.add("active");
    lucide.createIcons();

    if (typeof gsap !== "undefined") {
      gsap.fromTo(".modal-card", 
        { scale: 0.88, opacity: 0, y: 30 }, 
        { scale: 1, opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.6)" }
      );
    }
  }

  closeModal() {
    if (typeof gsap !== "undefined") {
      gsap.to(".modal-card", {
        scale: 0.92,
        opacity: 0,
        y: 20,
        duration: 0.25,
        ease: "power2.in",
        onComplete: () => {
          this.modalOverlay.classList.remove("active");
        }
      });
    } else {
      this.modalOverlay.classList.remove("active");
    }
  }

  async loadView(viewName) {
    this.currentView = viewName;
    switch (viewName) {
      case "dashboard":
        await this.renderDashboard();
        break;
      case "ideas":
        await this.renderIdeas();
        break;
      case "my-projects":
        await this.renderProjects("personal", "My Projects (Hardware & AI)", "Personal robotics, AI agents, and electronics projects");
        break;
      case "client-projects":
        await this.renderProjects("client", "Client Projects (Upwork / Fiverr)", "Client deliverables, deadlines, and milestone payments");
        break;
      case "tasks":
        await this.renderTasks();
        break;
      case "products":
        await this.renderProducts();
        break;
      case "inventory":
        await this.renderInventory();
        break;
      case "finance":
        await this.renderFinance();
        break;
      case "knowledge":
        await this.renderKnowledge();
        break;
      case "automation":
        await this.renderAutomation();
        break;
      default:
        await this.renderDashboard();
    }
    lucide.createIcons();
    this.animateViewEntrance();
  }

  refreshCurrentView() {
    this.loadView(this.currentView);
  }

  // Helper for safe JSON fetching with fallback
  async fetchJson(url, fallback = []) {
    try {
      const res = await fetch(url);
      if (!res.ok) {
        console.warn(`API responded with status ${res.status} for ${url}`);
        return fallback;
      }
      return await res.json();
    } catch (err) {
      console.warn(`Network/JSON error for ${url}:`, err);
      return fallback;
    }
  }

  // ==========================================
  // VIEW 1: DASHBOARD OVERVIEW
  // ==========================================
  async renderDashboard() {
    this.viewTitle.innerText = "Workspace Overview";
    this.viewSubtitle.innerText = "Central mission control for ideas, projects, inventory, and finances";

    try {
      const [projects, tasks, profit, alerts] = await Promise.all([
        this.fetchJson("/api/projects", []),
        this.fetchJson("/api/projects/tasks/all", []),
        this.fetchJson("/api/finance/profit-summary", { net_profit: 0, total_revenue: 0, total_cost: 0, platform_fees_and_shipping: 0, profit_margin_percent: 0 }),
        this.fetchJson("/api/inventory/alerts", { low_stock_count: 0 })
      ]);

      const projectList = Array.isArray(projects) ? projects : [];
      const taskList = Array.isArray(tasks) ? tasks : [];
      const activeProjects = projectList.filter(p => p.status === "active");
      const pendingTasks = taskList.filter(t => t.status !== "done");

      this.viewport.innerHTML = `
        <div class="grid-stats">
          <div class="stat-card blue">
            <div class="stat-icon"><i data-lucide="folder-kanban"></i></div>
            <div class="stat-val">${activeProjects.length}</div>
            <div class="stat-label">Active Projects (${projects.length} Total)</div>
          </div>
          <div class="stat-card amber">
            <div class="stat-icon"><i data-lucide="check-square"></i></div>
            <div class="stat-val">${pendingTasks.length}</div>
            <div class="stat-label">Pending Work Tasks</div>
          </div>
          <div class="stat-card green">
            <div class="stat-icon"><i data-lucide="dollar-sign"></i></div>
            <div class="stat-val">$${profit.net_profit?.toFixed(2) || '0.00'}</div>
            <div class="stat-label">Net Profit ($${profit.total_revenue?.toFixed(2) || '0.00'} Sales)</div>
          </div>
          <div class="stat-card purple">
            <div class="stat-icon"><i data-lucide="boxes"></i></div>
            <div class="stat-val">${alerts.low_stock_count || 0}</div>
            <div class="stat-label">Low Stock Component Alerts</div>
          </div>
        </div>

        <div class="section-grid">
          <!-- Active Projects Panel -->
          <div class="panel-card">
            <div class="panel-header">
              <h3>Active Project Pipelines</h3>
              <button class="btn btn-secondary" onclick="window.workspaceApp.showCreateProjectModal('personal')">
                <i data-lucide="plus"></i> New Project
              </button>
            </div>
            ${projects.slice(0, 4).map(p => `
              <div style="margin-bottom: 16px; padding: 12px; background: rgba(255,255,255,0.02); border-radius: var(--radius-md); border: 1px solid var(--border-subtle);">
                <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px;">
                  <strong style="font-size: 0.92rem;">${p.title}</strong>
                  <span class="status-pill status-${p.status}">${p.status}</span>
                </div>
                <div style="font-size: 0.78rem; color: var(--text-muted); margin-bottom: 6px;">
                  ${p.category.toUpperCase()} • ${p.client_name ? 'Client: ' + p.client_name : 'Personal'} • Budget: $${p.budget}
                </div>
                <div class="progress-bar-wrap">
                  <div class="progress-bar-fill" style="width: ${p.progress}%"></div>
                </div>
              </div>
            `).join('') || '<p class="text-muted">No projects created yet.</p>'}
          </div>

          <!-- Urgent Tasks Panel -->
          <div class="panel-card">
            <div class="panel-header">
              <h3>Priority Task Queue</h3>
              <button class="btn btn-secondary" onclick="window.workspaceApp.showCreateTaskModal()">
                <i data-lucide="plus"></i> Add Task
              </button>
            </div>
            ${pendingTasks.slice(0, 5).map(t => `
              <div style="display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--border-subtle);">
                <div>
                  <div style="font-size: 0.88rem; font-weight: 500;">${t.title}</div>
                  <div style="font-size: 0.75rem; color: var(--text-muted);">Due: ${t.due_date || 'No deadline'}</div>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                  <span class="status-pill status-${t.priority}">${t.priority}</span>
                  <button class="btn-icon" title="Mark Done" onclick="window.workspaceApp.toggleTaskDone(${t.id})">
                    <i data-lucide="check-circle-2"></i>
                  </button>
                </div>
              </div>
            `).join('') || '<p class="text-muted">No pending tasks. Great job!</p>'}
          </div>
        </div>
      `;
    } catch (err) {
      this.viewport.innerHTML = `<div class="panel-card"><p>Error loading dashboard: ${err.message}</p></div>`;
    }
  }

  // ==========================================
  // VIEW 2: IDEAS INBOX
  // ==========================================
  async renderIdeas() {
    this.viewTitle.innerText = "Ideas Inbox & Research";
    this.viewSubtitle.innerText = "Store raw ideas, score feasibility (1-10), and convert good ideas to projects";

    const ideas = await this.fetchJson("/api/ideas", []);

    this.viewport.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div><strong>${ideas.length}</strong> Ideas Recorded</div>
        <button class="btn btn-primary" onclick="window.workspaceApp.showCreateIdeaModal()">
          <i data-lucide="plus"></i> Capture New Idea
        </button>
      </div>

      <div class="panel-card">
        <table class="data-table">
          <thead>
            <tr>
              <th>Idea Title</th>
              <th>Category</th>
              <th>Score (1-10)</th>
              <th>Status</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            ${ideas.map(i => `
              <tr>
                <td>
                  <strong>${i.title}</strong>
                  <div style="font-size: 0.78rem; color: var(--text-muted);">${i.description || ''}</div>
                </td>
                <td><span class="status-pill status-planning">${i.category}</span></td>
                <td><strong style="color: var(--accent-amber); font-size: 1rem;">⭐ ${i.score}/10</strong></td>
                <td><span class="status-pill status-${i.status}">${i.status}</span></td>
                <td>
                  ${i.status !== 'converted' ? `
                    <button class="btn btn-secondary" style="font-size: 0.75rem; padding: 4px 10px;" onclick="window.workspaceApp.convertIdea(${i.id})">
                      <i data-lucide="arrow-right-circle"></i> Convert to Project
                    </button>
                  ` : `<span style="font-size: 0.78rem; color: var(--accent-emerald);">Converted (Proj #${i.converted_project_id})</span>`}
                </td>
              </tr>
            `).join('') || '<tr><td colspan="5">No ideas captured yet.</td></tr>'}
          </tbody>
        </table>
      </div>
    `;
  }

  // ==========================================
  // VIEW 3 & 4: PROJECTS (Personal / Client)
  // ==========================================
  async renderProjects(category, title, subtitle) {
    this.viewTitle.innerText = title;
    this.viewSubtitle.innerText = subtitle;

    const projects = await this.fetchJson(`/api/projects?category=${category}`, []);

    this.viewport.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div><strong>${projects.length}</strong> Projects in this pipeline</div>
        <button class="btn btn-primary" onclick="window.workspaceApp.showCreateProjectModal('${category}')">
          <i data-lucide="plus"></i> New ${category === 'client' ? 'Client' : 'Personal'} Project
        </button>
      </div>

      <div class="section-grid">
        ${projects.map(p => `
          <div class="panel-card">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 12px;">
              <h3 style="font-size: 1.05rem;">${p.title}</h3>
              <span class="status-pill status-${p.status}">${p.status}</span>
            </div>
            <p style="font-size: 0.82rem; color: var(--text-muted); margin-bottom: 14px;">${p.goal || 'No goal set.'}</p>
            
            ${category === 'client' ? `
              <div style="font-size: 0.78rem; color: var(--accent-cyan); margin-bottom: 10px;">
                Client: <strong>${p.client_name || 'Direct'}</strong>
              </div>
            ` : ''}

            <div style="display: flex; justify-content: space-between; font-size: 0.8rem; margin-bottom: 6px;">
              <span>Progress: <strong>${p.progress}%</strong></span>
              <span>Budget: <strong>$${p.budget}</strong></span>
            </div>
            <div class="progress-bar-wrap" style="margin-bottom: 16px;">
              <div class="progress-bar-fill" style="width: ${p.progress}%"></div>
            </div>

            <div style="display: flex; justify-content: space-between; align-items: center; border-top: 1px solid var(--border-subtle); padding-top: 12px;">
              <span style="font-size: 0.75rem; color: var(--text-dim);">Due: ${p.deadline || 'No deadline'}</span>
              <button class="btn btn-secondary" style="font-size: 0.75rem; padding: 4px 10px;" onclick="window.workspaceApp.showAddMilestoneModal(${p.id})">
                <i data-lucide="milestone"></i> Add Milestone
              </button>
            </div>
          </div>
        `).join('') || '<div class="panel-card"><p>No projects found in this category.</p></div>'}
      </div>
    `;
  }

  // ==========================================
  // VIEW 5: TASKS & ROADMAP
  // ==========================================
  async renderTasks() {
    this.viewTitle.innerText = "Tasks & Execution Roadmap";
    this.viewSubtitle.innerText = "Organize work by status: Todo, In Progress, Blocked, Done";

    const tasks = await this.fetchJson("/api/projects/tasks/all", []);

    const todo = tasks.filter(t => t.status === "todo");
    const inProg = tasks.filter(t => t.status === "in_progress");
    const blocked = tasks.filter(t => t.status === "blocked");
    const done = tasks.filter(t => t.status === "done");

    const renderColumn = (colTitle, list, statusKey) => `
      <div class="panel-card" style="min-height: 400px;">
        <div class="panel-header">
          <h4>${colTitle} (${list.length})</h4>
        </div>
        <div style="display: flex; flex-direction: column; gap: 10px;">
          ${list.map(t => `
            <div style="background: rgba(255,255,255,0.03); border: 1px solid var(--border-subtle); border-radius: var(--radius-md); padding: 12px;">
              <div style="font-size: 0.88rem; font-weight: 500; margin-bottom: 6px;">${t.title}</div>
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <span class="status-pill status-${t.priority}">${t.priority}</span>
                <select style="background: var(--bg-primary); color: #fff; border: 1px solid var(--border-subtle); font-size: 0.72rem; padding: 2px 6px; border-radius: 4px;" onchange="window.workspaceApp.updateTaskStatus(${t.id}, this.value)">
                  <option value="todo" ${t.status === 'todo' ? 'selected' : ''}>Todo</option>
                  <option value="in_progress" ${t.status === 'in_progress' ? 'selected' : ''}>In Progress</option>
                  <option value="blocked" ${t.status === 'blocked' ? 'selected' : ''}>Blocked</option>
                  <option value="done" ${t.status === 'done' ? 'selected' : ''}>Done</option>
                </select>
              </div>
            </div>
          `).join('') || '<p style="font-size: 0.78rem; color: var(--text-dim);">No tasks</p>'}
        </div>
      </div>
    `;

    this.viewport.innerHTML = `
      <div style="display: flex; justify-content: flex-end; margin-bottom: 20px;">
        <button class="btn btn-primary" onclick="window.workspaceApp.showCreateTaskModal()">
          <i data-lucide="plus"></i> Add New Task
        </button>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 16px;">
        ${renderColumn("To Do", todo, "todo")}
        ${renderColumn("In Progress", inProg, "in_progress")}
        ${renderColumn("Blocked", blocked, "blocked")}
        ${renderColumn("Done", done, "done")}
      </div>
    `;
  }

  // ==========================================
  // VIEW 6: PRODUCTS & BOM
  // ==========================================
  async renderProducts() {
    this.viewTitle.innerText = "Products & Bill of Materials (BOM)";
    this.viewSubtitle.innerText = "Commercial kits, SKU records, pricing, and required hardware parts";

    const products = await this.fetchJson("/api/products", []);

    this.viewport.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div><strong>${products.length}</strong> Products in catalog</div>
        <button class="btn btn-primary" onclick="window.workspaceApp.showCreateProductModal()">
          <i data-lucide="plus"></i> New Product
        </button>
      </div>

      <div class="panel-card">
        <table class="data-table">
          <thead>
            <tr>
              <th>Product Name & SKU</th>
              <th>Version</th>
              <th>Selling Price</th>
              <th>Build Cost</th>
              <th>Ready Stock</th>
              <th>BOM / Actions</th>
            </tr>
          </thead>
          <tbody>
            ${products.map(p => `
              <tr>
                <td>
                  <strong>${p.name}</strong>
                  <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--accent-cyan);">${p.sku}</div>
                </td>
                <td>${p.version || 'v1.0'}</td>
                <td><strong style="color: var(--accent-emerald);">$${(p.price || 0).toFixed(2)}</strong></td>
                <td>$${(p.cost || 0).toFixed(2)}</td>
                <td><strong>${p.stock || 0} units</strong></td>
                <td>
                  <button class="btn btn-secondary" style="font-size: 0.75rem; padding: 4px 10px;" onclick="window.workspaceApp.showBOMModal(${p.id}, '${p.name}')">
                    <i data-lucide="layers"></i> View BOM Parts
                  </button>
                </td>
              </tr>
            `).join('') || '<tr><td colspan="6">No products created yet.</td></tr>'}
          </tbody>
        </table>
      </div>
    `;
  }

  // ==========================================
  // VIEW 7: INVENTORY STOCK
  // ==========================================
  async renderInventory() {
    this.viewTitle.innerText = "Hardware Inventory & Parts";
    this.viewSubtitle.innerText = "Track microcontrollers, sensors, motors, and batteries with automatic low-stock alerts";

    const components = await this.fetchJson("/api/inventory", []);

    this.viewport.innerHTML = `
      <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px;">
        <div><strong>${components.length}</strong> Components Tracked</div>
        <button class="btn btn-primary" onclick="window.workspaceApp.showCreateComponentModal()">
          <i data-lucide="plus"></i> Add Component
        </button>
      </div>

      <div class="panel-card">
        <table class="data-table">
          <thead>
            <tr>
              <th>Part Name & SKU</th>
              <th>Category</th>
              <th>Stock Level</th>
              <th>Unit Cost</th>
              <th>Supplier</th>
              <th>Adjust Stock</th>
            </tr>
          </thead>
          <tbody>
            ${components.map(c => {
              const isLow = (c.stock_quantity || 0) <= (c.min_alert_threshold || 5);
              return `
                <tr style="${isLow ? 'background: rgba(244, 63, 94, 0.05);' : ''}">
                  <td>
                    <strong>${c.name}</strong>
                    <div style="font-family: var(--font-mono); font-size: 0.75rem; color: var(--text-dim);">${c.sku}</div>
                  </td>
                  <td><span class="status-pill status-planning">${c.category}</span></td>
                  <td>
                    <strong style="${isLow ? 'color: var(--accent-rose); font-size: 1.05rem;' : ''}">
                      ${c.stock_quantity || 0} units
                    </strong>
                    ${isLow ? '<span class="status-pill status-critical" style="margin-left: 6px;">LOW STOCK</span>' : ''}
                  </td>
                  <td>$${(c.unit_cost || 0).toFixed(2)}</td>
                  <td>${c.supplier || 'N/A'}</td>
                  <td>
                    <button class="btn btn-secondary" style="padding: 2px 8px;" onclick="window.workspaceApp.adjustStock(${c.id}, -1)">-</button>
                    <button class="btn btn-secondary" style="padding: 2px 8px; margin-left: 4px;" onclick="window.workspaceApp.adjustStock(${c.id}, +1)">+</button>
                  </td>
                </tr>
              `;
            }).join('') || '<tr><td colspan="6">No inventory components registered.</td></tr>'}
          </tbody>
        </table>
      </div>
    `;
  }

  // ==========================================
  // VIEW 8: FINANCE & PROFIT
  // ==========================================
  async renderFinance() {
    this.viewTitle.innerText = "Sales Orders & Net Profit";
    this.viewSubtitle.innerText = "Real-time tracking of revenue, costs, platform fees, and net profit margins";

    const [profit, orders, products] = await Promise.all([
      this.fetchJson("/api/finance/profit-summary", { total_revenue: 0, total_cost: 0, platform_fees_and_shipping: 0, net_profit: 0, profit_margin_percent: 0 }),
      this.fetchJson("/api/finance/orders", []),
      this.fetchJson("/api/products", [])
    ]);

    const totalCostAndFees = (profit.total_cost || 0) + (profit.platform_fees_and_shipping || 0);

    this.viewport.innerHTML = `
      <div class="grid-stats">
        <div class="stat-card green">
          <div class="stat-icon"><i data-lucide="trending-up"></i></div>
          <div class="stat-val">$${(profit.total_revenue || 0).toFixed(2)}</div>
          <div class="stat-label">Gross Revenue</div>
        </div>
        <div class="stat-card amber">
          <div class="stat-icon"><i data-lucide="receipt"></i></div>
          <div class="stat-val">$${totalCostAndFees.toFixed(2)}</div>
          <div class="stat-label">Costs & Platform Fees</div>
        </div>
        <div class="stat-card blue">
          <div class="stat-icon"><i data-lucide="wallet"></i></div>
          <div class="stat-val">$${(profit.net_profit || 0).toFixed(2)}</div>
          <div class="stat-label">Net Profit (${profit.profit_margin_percent || 0}% Margin)</div>
        </div>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <h3>Customer Orders History</h3>
          <button class="btn btn-primary" onclick="window.workspaceApp.showCreateOrderModal()">
            <i data-lucide="plus"></i> Record Sale
          </button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Order ID</th>
              <th>Customer</th>
              <th>Quantity</th>
              <th>Sale Price</th>
              <th>Platform / Ship Fees</th>
              <th>Net Profit</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            ${orders.map(o => `
              <tr>
                <td><span style="font-family: var(--font-mono);">#ORD-${o.id}</span></td>
                <td><strong>${o.customer_name}</strong></td>
                <td>${o.quantity}x</td>
                <td>$${(o.sale_price || 0).toFixed(2)}</td>
                <td>$${((o.platform_fee || 0) + (o.shipping_cost || 0)).toFixed(2)}</td>
                <td><strong style="color: var(--accent-emerald);">+$${(o.net_profit || 0).toFixed(2)}</strong></td>
                <td><span class="status-pill status-active">${o.status}</span></td>
              </tr>
            `).join('') || '<tr><td colspan="7">No orders logged yet.</td></tr>'}
          </tbody>
        </table>
      </div>
    `;
  }

  // ==========================================
  // VIEW 9: KNOWLEDGE & PROJECT MEMORY
  // ==========================================
  async renderKnowledge() {
    this.viewTitle.innerText = "Project Memory & Knowledge Base";
    this.viewSubtitle.innerText = "Decisions, experiments, resolved blockers, and technical documentation";

    const [decisions, problems, notes] = await Promise.all([
      this.fetchJson("/api/knowledge/decisions", []),
      this.fetchJson("/api/knowledge/problems", []),
      this.fetchJson("/api/knowledge/notes", [])
    ]);

    this.viewport.innerHTML = `
      <div class="section-grid">
        <!-- Architectural Decisions -->
        <div class="panel-card">
          <div class="panel-header">
            <h3>Decisions Memory</h3>
            <button class="btn btn-secondary" onclick="window.workspaceApp.showCreateDecisionModal()">
              <i data-lucide="plus"></i> Add Decision
            </button>
          </div>
          ${decisions.map(d => `
            <div style="margin-bottom: 12px; padding: 12px; background: rgba(255,255,255,0.02); border-radius: var(--radius-md); border: 1px solid var(--border-subtle);">
              <strong style="font-size: 0.9rem;">${d.title}</strong>
              <p style="font-size: 0.8rem; color: var(--text-muted); margin-top: 4px;">${d.rationale}</p>
            </div>
          `).join('') || '<p class="text-muted">No decisions recorded yet.</p>'}
        </div>

        <!-- Problems & Blockers -->
        <div class="panel-card">
          <div class="panel-header">
            <h3>Blockers & Troubleshooting</h3>
            <button class="btn btn-secondary" onclick="window.workspaceApp.showCreateProblemModal()">
              <i data-lucide="plus"></i> Log Blocker
            </button>
          </div>
          ${problems.map(p => `
            <div style="margin-bottom: 12px; padding: 12px; background: rgba(255,255,255,0.02); border-radius: var(--radius-md); border: 1px solid var(--border-subtle);">
              <div style="display: flex; justify-content: space-between; align-items: center;">
                <strong style="font-size: 0.9rem;">${p.title}</strong>
                <span class="status-pill status-${p.status}">${p.status}</span>
              </div>
              <p style="font-size: 0.8rem; color: var(--accent-rose); margin-top: 4px;">${p.blocker_details}</p>
              ${p.resolution ? `<div style="font-size: 0.78rem; color: var(--accent-emerald); margin-top: 4px;">✓ Solution: ${p.resolution}</div>` : ''}
            </div>
          `).join('') || '<p class="text-muted">No blockers logged.</p>'}
        </div>
      </div>
    `;
  }

  // ==========================================
  // VIEW 10: AUTOMATION & SYSTEM
  // ==========================================
  async renderAutomation() {
    this.viewTitle.innerText = "Automation Engine & System Watcher";
    this.viewSubtitle.innerText = "Real-time background watchdog file logs and hardware resource telemetry";

    const [metrics, logs] = await Promise.all([
      this.fetchJson("/api/system/metrics", {}),
      this.fetchJson("/api/system/automation-logs", [])
    ]);

    this.viewport.innerHTML = `
      <div class="grid-stats">
        <div class="stat-card blue">
          <div class="stat-icon"><i data-lucide="cpu"></i></div>
          <div class="stat-val">${metrics.cpu?.percent || 0}%</div>
          <div class="stat-label">CPU Usage (${metrics.cpu?.cores || 0} Cores)</div>
        </div>
        <div class="stat-card purple">
          <div class="stat-icon"><i data-lucide="server"></i></div>
          <div class="stat-val">${metrics.memory?.percent || 0}%</div>
          <div class="stat-label">RAM Usage (${metrics.memory?.used_gb} / ${metrics.memory?.total_gb} GB)</div>
        </div>
        <div class="stat-card green">
          <div class="stat-icon"><i data-lucide="hard-drive"></i></div>
          <div class="stat-val">${metrics.disk?.free_gb || 0} GB</div>
          <div class="stat-label">Free Storage (${metrics.os || 'Windows'})</div>
        </div>
      </div>

      <div class="panel-card">
        <div class="panel-header">
          <h3>Watchdog File Monitor & Automation Events Log</h3>
          <span class="status-pill status-active">Background Watcher Active</span>
        </div>
        <div style="max-height: 380px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px;">
          ${logs.map(l => `
            <div style="font-family: var(--font-mono); font-size: 0.78rem; padding: 8px 12px; background: rgba(0,0,0,0.3); border-radius: var(--radius-sm); border-left: 3px solid var(--accent-primary);">
              <span style="color: var(--accent-cyan);">[${new Date(l.created_at).toLocaleTimeString()}]</span>
              <span style="color: var(--text-main); margin-left: 8px;">${l.event_description}</span>
            </div>
          `).join('') || '<p class="text-muted">No watchdog events yet. Edit any project file to see live triggers!</p>'}
        </div>
      </div>
    `;
  }

  // ==========================================
  // MODALS & ACTIONS
  // ==========================================
  showCreateProjectModal(category = "personal") {
    this.openModal(`Create New ${category === 'client' ? 'Client' : 'Personal'} Project`, `
      <form id="form-create-project">
        <div class="form-group">
          <label>Project Title</label>
          <input type="text" id="p-title" required placeholder="e.g. Quadruped Robot / Upwork ML Classifier">
        </div>
        ${category === 'client' ? `
          <div class="form-group">
            <label>Client Name</label>
            <input type="text" id="p-client" placeholder="e.g. Acme Corp / Upwork Client">
          </div>
        ` : ''}
        <div class="form-group">
          <label>Goal & Requirements</label>
          <textarea id="p-goal" rows="3" placeholder="What does this project accomplish?"></textarea>
        </div>
        <div class="form-group">
          <label>Budget ($ USD)</label>
          <input type="number" id="p-budget" value="150" step="10">
        </div>
        <div class="form-group">
          <label>Target Deadline</label>
          <input type="date" id="p-deadline">
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Create Project</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-project").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/projects", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("p-title").value,
          category: category,
          client_name: document.getElementById("p-client")?.value || null,
          goal: document.getElementById("p-goal").value,
          budget: parseFloat(document.getElementById("p-budget").value) || 0,
          deadline: document.getElementById("p-deadline").value || null,
          status: "planning"
        })
      });
      this.closeModal();
      this.refreshCurrentView();
    });
  }

  showCreateTaskModal() {
    this.openModal("Add New Task", `
      <form id="form-create-task">
        <div class="form-group">
          <label>Task Title</label>
          <input type="text" id="t-title" required placeholder="e.g. Assemble ESC motor wiring">
        </div>
        <div class="form-group">
          <label>Project ID (Target Project)</label>
          <input type="number" id="t-project-id" value="1" required>
        </div>
        <div class="form-group">
          <label>Priority</label>
          <select id="t-priority">
            <option value="low">Low</option>
            <option value="medium" selected>Medium</option>
            <option value="high">High</option>
            <option value="critical">Critical</option>
          </select>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Task</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-task").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/projects/tasks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("t-title").value,
          project_id: parseInt(document.getElementById("t-project-id").value),
          priority: document.getElementById("t-priority").value,
          status: "todo"
        })
      });
      this.closeModal();
      this.refreshCurrentView();
    });
  }

  showCreateIdeaModal() {
    this.openModal("Capture Raw Idea", `
      <form id="form-create-idea">
        <div class="form-group">
          <label>Idea Name</label>
          <input type="text" id="i-title" required placeholder="e.g. Autonomous Lawn Mower">
        </div>
        <div class="form-group">
          <label>Description & Vision</label>
          <textarea id="i-desc" rows="3"></textarea>
        </div>
        <div class="form-group">
          <label>Category</label>
          <input type="text" id="i-cat" value="Robotics / AI">
        </div>
        <div class="form-group">
          <label>Feasibility Score (1 - 10)</label>
          <input type="number" id="i-score" min="1" max="10" value="8">
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Idea</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-idea").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/ideas", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          title: document.getElementById("i-title").value,
          description: document.getElementById("i-desc").value,
          category: document.getElementById("i-cat").value,
          score: parseInt(document.getElementById("i-score").value)
        })
      });
      this.closeModal();
      this.refreshCurrentView();
      this.updateStatsBadges();
    });
  }

  async convertIdea(ideaId) {
    if (confirm("Kya aap is Idea ko active Project mein convert karna chahte hain? AI initial starter tasks create karega.")) {
      const res = await fetch(`/api/ideas/${ideaId}/convert-to-project`, { method: "POST" });
      const data = await res.json();
      alert(`🎉 ${data.message}`);
      this.refreshCurrentView();
    }
  }

  showCreateComponentModal() {
    this.openModal("Add Hardware Component to Inventory", `
      <form id="form-create-comp">
        <div class="form-group">
          <label>Component Name</label>
          <input type="text" id="c-name" required placeholder="e.g. Raspberry Pi Zero 2W">
        </div>
        <div class="form-group">
          <label>SKU (Unique Part Number)</label>
          <input type="text" id="c-sku" required placeholder="e.g. COMP-RPI-ZERO2">
        </div>
        <div class="form-group">
          <label>Initial Stock Quantity</label>
          <input type="number" id="c-stock" value="10">
        </div>
        <div class="form-group">
          <label>Low-Stock Alert Threshold</label>
          <input type="number" id="c-thresh" value="4">
        </div>
        <div class="form-group">
          <label>Unit Cost ($ USD)</label>
          <input type="number" id="c-cost" step="0.1" value="15.0">
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Save to Inventory</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-comp").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/inventory", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          name: document.getElementById("c-name").value,
          sku: document.getElementById("c-sku").value,
          stock_quantity: parseInt(document.getElementById("c-stock").value),
          min_alert_threshold: parseInt(document.getElementById("c-thresh").value),
          unit_cost: parseFloat(document.getElementById("c-cost").value)
        })
      });
      this.closeModal();
      this.refreshCurrentView();
      this.updateStatsBadges();
    });
  }

  async adjustStock(compId, delta) {
    await fetch(`/api/inventory/${compId}/stock?delta=${delta}`, { method: "PATCH" });
    this.refreshCurrentView();
    this.updateStatsBadges();
  }

  async updateTaskStatus(taskId, status) {
    await fetch(`/api/projects/tasks/${taskId}`, {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: status })
    });
    this.refreshCurrentView();
  }

  async toggleTaskDone(taskId) {
    await this.updateTaskStatus(taskId, "done");
  }

  async showBOMModal(productId, productName) {
    const bom = await fetch(`/api/products/${productId}/bom`).then(r => r.json());
    this.openModal(`Bill of Materials (BOM) — ${productName}`, `
      <table class="data-table" style="margin-bottom: 20px;">
        <thead>
          <tr>
            <th>Required Component</th>
            <th>Quantity Needed</th>
            <th>Unit Cost</th>
            <th>In Stock</th>
          </tr>
        </thead>
        <tbody>
          ${bom.map(b => `
            <tr>
              <td><strong>${b.component_name}</strong> (${b.sku})</td>
              <td>${b.quantity_needed}x</td>
              <td>$${b.unit_cost.toFixed(2)}</td>
              <td><span style="${b.in_stock < b.quantity_needed ? 'color: var(--accent-rose); font-weight: 700;' : ''}">${b.in_stock} available</span></td>
            </tr>
          `).join('') || '<tr><td colspan="4">No components linked to BOM yet.</td></tr>'}
        </tbody>
      </table>
      <div class="form-actions">
        <button class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Close</button>
      </div>
    `);
  }

  showCreateOrderModal() {
    this.openModal("Record Customer Order / Sale", `
      <form id="form-create-order">
        <div class="form-group">
          <label>Product ID</label>
          <input type="number" id="o-prod-id" value="1" required>
        </div>
        <div class="form-group">
          <label>Customer Name</label>
          <input type="text" id="o-cust" value="Direct Client" required>
        </div>
        <div class="form-group">
          <label>Quantity</label>
          <input type="number" id="o-qty" value="1" min="1">
        </div>
        <div class="form-group">
          <label>Sale Price ($ USD per unit)</label>
          <input type="number" id="o-price" value="199.0" step="0.5">
        </div>
        <div class="form-group">
          <label>Platform Fee / Commission ($)</label>
          <input type="number" id="o-fee" value="15.0" step="0.5">
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Complete Sale</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-order").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/finance/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_id: parseInt(document.getElementById("o-prod-id").value),
          customer_name: document.getElementById("o-cust").value,
          quantity: parseInt(document.getElementById("o-qty").value),
          sale_price: parseFloat(document.getElementById("o-price").value),
          platform_fee: parseFloat(document.getElementById("o-fee").value),
          shipping_cost: 10.0
        })
      });
      this.closeModal();
      this.refreshCurrentView();
      this.updateStatsBadges();
    });
  }

  showCreateDecisionModal() {
    this.openModal("Record Technical / Architectural Decision", `
      <form id="form-create-dec">
        <div class="form-group">
          <label>Target Project ID</label>
          <input type="number" id="d-proj" value="1" required>
        </div>
        <div class="form-group">
          <label>Decision Title</label>
          <input type="text" id="d-title" required placeholder="e.g. Chose FastAPI over Flask for async IO">
        </div>
        <div class="form-group">
          <label>Rationale (Why did you decide this?)</label>
          <textarea id="d-rat" rows="3" required></textarea>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Save to Memory</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-dec").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/knowledge/decisions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: parseInt(document.getElementById("d-proj").value),
          title: document.getElementById("d-title").value,
          rationale: document.getElementById("d-rat").value
        })
      });
      this.closeModal();
      this.refreshCurrentView();
    });
  }

  showCreateProblemModal() {
    this.openModal("Log Blocker / Issue for AI Troubleshooting", `
      <form id="form-create-prob">
        <div class="form-group">
          <label>Target Project ID</label>
          <input type="number" id="prob-proj" value="1" required>
        </div>
        <div class="form-group">
          <label>Problem Summary</label>
          <input type="text" id="prob-title" required placeholder="e.g. Motor driver overheating at 80% PWM">
        </div>
        <div class="form-group">
          <label>Blocker Details</label>
          <textarea id="prob-details" rows="3" required placeholder="Describe what happens, error logs, or symptoms..."></textarea>
        </div>
        <div class="form-actions">
          <button type="button" class="btn btn-secondary" onclick="window.workspaceApp.closeModal()">Cancel</button>
          <button type="submit" class="btn btn-primary">Log Issue</button>
        </div>
      </form>
    `);

    document.getElementById("form-create-prob").addEventListener("submit", async (e) => {
      e.preventDefault();
      await fetch("/api/knowledge/problems", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          project_id: parseInt(document.getElementById("prob-proj").value),
          title: document.getElementById("prob-title").value,
          blocker_details: document.getElementById("prob-details").value,
          status: "open"
        })
      });
      this.closeModal();
      this.refreshCurrentView();
    });
  }

  // ==========================================
  // BADGES & SYSTEM METRICS POLLING
  // ==========================================
  async updateStatsBadges() {
    try {
      const [ideas, alerts] = await Promise.all([
        fetch("/api/ideas?status=inbox").then(r => r.json()),
        fetch("/api/inventory/alerts").then(r => r.json())
      ]);

      const ideasBadge = document.getElementById("ideas-badge");
      if (ideasBadge) ideasBadge.innerText = ideas.length;

      const stockBadge = document.getElementById("low-stock-badge");
      if (stockBadge) stockBadge.innerText = alerts.low_stock_count || 0;
    } catch (e) {
      // ignore
    }
  }

  startSystemMetricsPolling() {
    const fetchMetrics = async () => {
      try {
        const res = await fetch("/api/system/metrics");
        const data = await res.json();
        const cpuEl = document.getElementById("sys-cpu");
        const ramEl = document.getElementById("sys-ram");
        if (cpuEl) cpuEl.innerText = `${data.cpu?.percent || 0}%`;
        if (ramEl) ramEl.innerText = `${data.memory?.percent || 0}%`;
      } catch (err) {
        // ignore
      }
    };

    fetchMetrics();
    setInterval(fetchMetrics, 4000);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  window.workspaceApp = new WorkspaceApp();
});
