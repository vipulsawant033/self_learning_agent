(() => {
  // Cache frequently used dialog elements and the server-side chat session ID.
  const el = id => document.getElementById(id);
  const chat = el("chat"), question = el("question"), messages = el("messages");
  let session;

  // Add a message bubble and keep the latest message visible.
  function bubble(text, who) {
    const p = document.createElement("div");
    p.className = who;
    p.textContent = text;
    messages.append(p);
    messages.scrollTop = messages.scrollHeight;
  }

  // Send text, attachment, or clear actions to the chat API.
  async function send(payload) {
    // Temporarily disable dialog controls to prevent overlapping requests.
    const controls = chat.querySelectorAll("button:not(#dismiss),input");
    controls.forEach(c => c.disabled = true);
    try {
      const response = await fetch("/chat", {method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify({...payload,session})});
      if (!response.ok) throw Error(await response.text());
      const reply = await response.json();
      session = reply.session;

      // File and clear actions start a new conversation view.
      if (payload.file || payload.clear) {
        messages.replaceChildren();
        el("source").textContent = payload.file || "Text, Markdown or PDF · up to 2 MB";
        question.placeholder = payload.file ? "Summarize this" : "What is due tomorrow?";
      }
      if (reply.answer) bubble(reply.answer,"reply");
    } catch(error) {
      // A failed clear resets local session state; other failures show an error reply.
      if (payload.clear) {
        session = undefined;
        messages.replaceChildren();
        el("source").textContent = "No attachment";
      } else bubble(error.message,"reply");
    } finally {
      // Restore controls and return keyboard focus to the question field.
      controls.forEach(c => c.disabled = false);
      if (chat.open) question.focus();
    }
  }

  // Open the chat modal and prepare it for a new question.
  el("ask").onclick = () => {
    el("sample").hidden = el("demo").hidden;
    chat.showModal();
    question.focus();
  };

  // Close the dialog or reset the conversation.
  el("dismiss").onclick = () => chat.close();
  el("clearChat").onclick = () => send({clear:true});

  // Open the hidden file picker and provide a built-in sample attachment.
  el("attach").onclick = () => el("upload").click();
  el("sample").onclick = () => send({file:"trees.md",content:btoa(
    "Decision trees split examples by feature values.\nEntropy measures uncertainty in class labels.\nInformation gain measures the reduction in entropy after splitting.")});

  // Validate the selected file, then read it as base64 for the upload API.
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

  // Submit a trimmed question and immediately display the user's message.
  el("chatForm").onsubmit = event => {
    event.preventDefault();
    const text = question.value.trim();
    if (!text) return;
    bubble(text,"mine");
    question.value = "";
    send({question:text});
  };
})();
