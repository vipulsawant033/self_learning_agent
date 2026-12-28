(() => {
  const el = id => document.getElementById(id);
  const chat = el("chat"), question = el("question"), messages = el("messages");
  let session;
  function bubble(text, who) {
    const p = document.createElement("div");
    p.className = who;
    p.textContent = text;
    messages.append(p);
    messages.scrollTop = messages.scrollHeight;
  }
  async function send(payload) {
    const controls = chat.querySelectorAll("button:not(#dismiss),input");
    controls.forEach(c => c.disabled = true);
    try {
      const response = await fetch("/chat", {method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({...payload,session})});
      if (!response.ok) throw Error(await response.text());
      const reply = await response.json();
      session = reply.session;
      if (payload.file || payload.clear) {
        messages.replaceChildren();
        el("source").textContent = payload.file || "Text, Markdown or PDF · up to 2 MB";
        question.placeholder = payload.file ? "Summarize this" : "What is due tomorrow?";
      }
      if (reply.answer) bubble(reply.answer,"reply");
    } catch(error) {
      if (payload.clear) {
        session = undefined;
        messages.replaceChildren();
        el("source").textContent = "No attachment";
      } else bubble(error.message,"reply");
    } finally {
      controls.forEach(c => c.disabled = false);
      if (chat.open) question.focus();
    }
  }
  el("ask").onclick = () => {
    el("sample").hidden = el("demo").hidden;
    chat.showModal();
    question.focus();
  };
  el("dismiss").onclick = () => chat.close();
  el("clearChat").onclick = () => send({clear:true});
  el("attach").onclick = () => el("upload").click();
  el("sample").onclick = () => send({file:"trees.md",content:btoa(
    "Decision trees split examples by feature values.\nEntropy measures uncertainty in class labels.\nInformation gain measures the reduction in entropy after splitting.")});
  el("upload").onchange = event => {
    const file = event.target.files[0];
    event.target.value = "";
    if (!file) return;
    if (file.size > 2000000) return bubble("Maximum upload is 2 MB.","reply");
    const reader = new FileReader();
    reader.onload = () => send({file:file.name,content:reader.result.split(",")[1]});
    reader.onerror = () => bubble("Could not read file.","reply");
    reader.readAsDataURL(file);
  };
  el("chatForm").onsubmit = event => {
    event.preventDefault();
    const text = question.value.trim();
    if (!text) return;
    bubble(text,"mine");
    question.value = "";
    send({question:text});
  };
})();
