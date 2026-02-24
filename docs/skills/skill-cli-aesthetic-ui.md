# Skill: CLI Aesthetic UI — CSS + Jinja2

How to build Velodex's dark terminal-look web UI.

---

## Colour Palette (copy into `static/css/main.css`)

```css
:root {
  --bg-primary:    #0d0d0d;
  --bg-secondary:  #141414;
  --bg-elevated:   #1a1a1a;
  --bg-card:       #1e1e1e;
  --text-primary:  #e0e0e0;
  --text-muted:    #888888;
  --text-dim:      #555555;
  --accent-green:  #00ff41;
  --accent-cyan:   #00bcd4;
  --accent-yellow: #ffcc00;
  --accent-red:    #ff4444;
  --accent-orange: #ff8800;
  --border:        #2a2a2a;
  --border-accent: #333333;
  --font-mono:     'JetBrains Mono', 'Fira Code', 'Courier New', monospace;
  --font-ui:       'Inter', system-ui, -apple-system, sans-serif;
}

* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  background: var(--bg-primary);
  color: var(--text-primary);
  font-family: var(--font-ui);
  font-size: 14px;
  line-height: 1.6;
}
```

---

## Navigation Bar

```css
.velo-nav {
  position: fixed; top: 0; left: 0; right: 0; z-index: 100;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--accent-green);
  padding: 0 24px;
  height: 52px;
  display: flex; align-items: center; gap: 32px;
}
.velo-nav__logo {
  font-family: var(--font-mono);
  font-size: 18px;
  font-weight: 700;
  color: var(--accent-green);
  letter-spacing: 2px;
  text-decoration: none;
}
.velo-nav__link {
  color: var(--text-muted);
  text-decoration: none;
  font-size: 13px;
  transition: color 0.15s;
}
.velo-nav__link:hover,
.velo-nav__link--active { color: var(--accent-cyan); }
.velo-nav__run-btn {
  margin-left: auto;
  background: transparent;
  border: 1px solid var(--accent-green);
  color: var(--accent-green);
  padding: 6px 16px;
  font-family: var(--font-mono);
  font-size: 12px;
  cursor: pointer;
  transition: background 0.15s;
}
.velo-nav__run-btn:hover { background: rgba(0,255,65,0.1); }
```

---

## Data Tables

```css
.velo-table {
  width: 100%;
  border-collapse: collapse;
  font-family: var(--font-mono);
  font-size: 13px;
}
.velo-table th {
  background: var(--bg-elevated);
  color: var(--accent-cyan);
  padding: 8px 12px;
  text-align: left;
  border-bottom: 1px solid var(--accent-cyan);
  font-weight: 600;
  letter-spacing: 0.5px;
  text-transform: uppercase;
  font-size: 11px;
}
.velo-table td {
  padding: 7px 12px;
  border-bottom: 1px solid var(--border);
}
.velo-table tr:nth-child(even) td { background: var(--bg-secondary); }
.velo-table tr:hover td { background: var(--bg-elevated); }
```

---

## Position Badges

```css
.velo-badge {
  display: inline-block;
  padding: 2px 8px;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 700;
  border: 1px solid;
}
.velo-badge--win    { color: var(--accent-green);  border-color: var(--accent-green);  background: rgba(0,255,65,0.08); }
.velo-badge--podium { color: var(--accent-yellow); border-color: var(--accent-yellow); background: rgba(255,204,0,0.08); }
.velo-badge--top10  { color: var(--accent-cyan);   border-color: var(--accent-cyan);   background: rgba(0,188,212,0.08); }
.velo-badge--dnf    { color: var(--accent-red);    border-color: var(--accent-red);    background: rgba(255,68,68,0.08); }
.velo-badge--dns    { color: var(--text-dim);      border-color: var(--text-dim); }
```

---

## Cards

```css
.velo-card {
  background: var(--bg-card);
  border: 1px solid var(--border);
  padding: 16px 20px;
  box-shadow: 0 0 12px rgba(0,255,65,0.04);
}
.velo-card__title {
  font-family: var(--font-mono);
  color: var(--accent-cyan);
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 1px;
  margin-bottom: 8px;
}
.velo-card__value {
  font-size: 28px;
  font-weight: 700;
  color: var(--accent-green);
  font-family: var(--font-mono);
}
```

---

## Section Headers

```css
.velo-section-header {
  font-family: var(--font-mono);
  color: var(--accent-cyan);
  font-size: 13px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 1px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border-accent);
  margin-bottom: 16px;
}
.velo-section-header::before { content: "▶ "; color: var(--accent-green); }
```

---

## base.html Template

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{% block title %}Velodex{% endblock %} — Velodex</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="{{ url_for('static', path='css/main.css') }}">
</head>
<body>
  <nav class="velo-nav">
    <a href="/" class="velo-nav__logo">VELODEX</a>
    <a href="/" class="velo-nav__link {% if active_nav == 'dashboard' %}velo-nav__link--active{% endif %}">Dashboard</a>
    <a href="/leaderboard" class="velo-nav__link {% if active_nav == 'leaderboard' %}velo-nav__link--active{% endif %}">Leaderboard</a>
    <a href="/entities" class="velo-nav__link {% if active_nav == 'entities' %}velo-nav__link--active{% endif %}">Entities</a>
    <a href="/reports" class="velo-nav__link {% if active_nav == 'reports' %}velo-nav__link--active{% endif %}">Reports</a>
    <a href="/settings" class="velo-nav__link {% if active_nav == 'settings' %}velo-nav__link--active{% endif %}">Settings</a>
    <button class="velo-nav__run-btn" onclick="triggerRun()">▶ RUN DIGEST</button>
  </nav>

  <main class="velo-main">
    {% block content %}{% endblock %}
  </main>

  <!-- Run progress overlay -->
  <div id="run-overlay" class="velo-run-overlay" style="display:none">
    <div class="velo-run-overlay__box">
      <div class="velo-run-overlay__title">🚴 RUNNING DIGEST...</div>
      <div class="velo-run-overlay__msg" id="run-msg">Initialising...</div>
      <div class="velo-progress"><div class="velo-progress__bar" id="run-bar"></div></div>
    </div>
  </div>

  <script src="{{ url_for('static', path='js/app.js') }}"></script>
  {% block scripts %}{% endblock %}
</body>
</html>
```

---

## Run-Now JS Pattern (app.js)

```javascript
async function triggerRun() {
  document.getElementById('run-overlay').style.display = 'flex';
  animateProgress();

  const res = await fetch('/api/run', { method: 'POST' });
  const { run_id } = await res.json();

  pollRunStatus(run_id);
}

function pollRunStatus(runId) {
  const interval = setInterval(async () => {
    const res = await fetch(`/api/run/status/${runId}`);
    const data = await res.json();

    document.getElementById('run-msg').textContent = data.message || '';

    if (data.status === 'complete') {
      clearInterval(interval);
      document.getElementById('run-msg').textContent = '✔ Complete — reloading...';
      setTimeout(() => location.reload(), 1500);
    } else if (data.status === 'error') {
      clearInterval(interval);
      document.getElementById('run-msg').textContent = '✘ Error: ' + data.message;
      document.getElementById('run-overlay').style.display = 'none';
    }
  }, 2000);
}
```
