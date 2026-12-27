const $ = id => document.getElementById(id);
async function request(url, options={}) {
  const response = await fetch(url, {headers: {"Content-Type":"application/json"}, ...options});
  const data = await response.json();
  if (!response.ok) throw new Error(data.detail || "Request failed");
  return data;
}
function esc(value) {
  const node = document.createElement("span");
  node.textContent = String(value ?? "");
  return node.innerHTML;
}
function renderTasks(tasks) {
  $("count").textContent = tasks.length + (tasks.length === 1 ? " task" : " tasks");
  $("tasks").innerHTML = tasks.length ? tasks.map(t => `<article class="task"><div><h3>${esc(t.title)}</h3><p>${esc(t.description)}</p><div class="meta"><span class="tag ${t.priority === "high" ? "high" : ""}">${esc(t.priority)} priority</span><span class="tag">${esc(t.category)}</span><span class="tag">${esc(t.status)}</span>${t.due_date ? `<span class="tag">Due ${esc(t.due_date)}</span>` : ""}<span class="tag">via ${esc(t.source)}</span></div></div><div class="actions">${t.status === "pending" ? `<button onclick="decide(${t.id},'approve')">Approve</button><button class="reject" onclick="decide(${t.id},'reject')">Reject</button>` : ""}</div></article>`).join("") : '<div class="empty">No tasks yet. Analyze a message to get started.</div>';
}
async function loadTasks() { renderTasks(await request("/api/tasks")); }
async function decide(id, action) {
  try { await request(`/api/tasks/${id}/${action}`, {method:"POST"}); await loadTasks(); }
  catch (error) { $("feedback").textContent = error.message; }
}
window.decide = decide;
$("analyze").addEventListener("click", async () => {
  const text = $("message").value.trim();
  if (text.length < 3) { $("feedback").textContent = "Please enter at least 3 characters."; return; }
  $("analyze").disabled = true; $("feedback").textContent = "Analyzing…";
  try {
    const result = await request("/api/analyze", {method:"POST", body:JSON.stringify({text})});
    $("feedback").textContent = `Analysis complete · provider: ${result.provider}`;
    await loadTasks();
  } catch (error) { $("feedback").textContent = error.message; }
  finally { $("analyze").disabled = false; }
});
(async () => {
  try {
    const health = await request("/api/health");
    $("provider").textContent = health.configured_provider === "openai" ? "OpenAI configured" : "Rules demo mode";
    await loadTasks();
  } catch (error) { $("feedback").textContent = error.message; }
})();