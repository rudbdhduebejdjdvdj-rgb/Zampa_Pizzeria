const $=id=>document.getElementById(id);let last="";
function add(t,c){const d=document.createElement("div");d.className="bubble "+c;d.textContent=t;$("messages").appendChild(d);$("messages").scrollTop=$("messages").scrollHeight}
$("chat-form").addEventListener("submit",async e=>{e.preventDefault();const message=$("message").value.trim();if(!message)return;$("message").value="";add(message,"user");try{const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message})});const d=await r.json();if(!r.ok)throw Error(d.detail);last=d.answer;add(last,"bot")}catch(x){add("Error: "+x.message,"bot")}});
$("speak").onclick=async()=>{if(last)await fetch("/api/speak",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({text:last})})};
$("tv").onclick=async()=>{$("tvout").textContent="Comprobando...";const r=await fetch("/api/tv/check");$("tvout").textContent=JSON.stringify(await r.json(),null,2)};
$("start").onclick=async()=>{const r=await fetch("/api/vision/start",{method:"POST"});$("camout").textContent=JSON.stringify(await r.json(),null,2)};
$("stop").onclick=async()=>{const r=await fetch("/api/vision/stop",{method:"POST"});$("camout").textContent=JSON.stringify(await r.json(),null,2)};
setInterval(async()=>{try{const r=await fetch("/api/vision/status");$("camout").textContent=JSON.stringify(await r.json(),null,2)}catch{}},1800);

let recorder=null, micStream=null, chunks=[];
$("mic").onclick=async()=>{
  if(recorder && recorder.state==="recording"){recorder.stop();return}
  if(!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder){
    $("micstatus").textContent="Este navegador no permite grabación de audio.";return;
  }
  try{
    micStream=await navigator.mediaDevices.getUserMedia({audio:true});
    chunks=[];
    const preferred=MediaRecorder.isTypeSupported("audio/webm;codecs=opus")?"audio/webm;codecs=opus":"";
    recorder=new MediaRecorder(micStream,preferred?{mimeType:preferred}:{});
    recorder.ondataavailable=e=>{if(e.data.size)chunks.push(e.data)};
    recorder.onstop=async()=>{
      micStream?.getTracks().forEach(t=>t.stop());micStream=null;
      $("mic").textContent="Hablar con ULTRON";
      $("micstatus").textContent="Procesando audio localmente...";
      const mime=recorder.mimeType||"audio/webm";
      const ext=mime.includes("mp4")?"mp4":mime.includes("ogg")?"ogg":"webm";
      const blob=new Blob(chunks,{type:mime});
      const form=new FormData();form.append("file",blob,"ultron."+ext);
      try{
        const r=await fetch("/api/voice/transcribe",{method:"POST",body:form});
        const d=await r.json();if(!r.ok)throw Error(d.detail||"Error de voz");
        add("Has dicho: "+d.transcript,"user");last=d.answer;add(last,"bot");
        $("micstatus").textContent="Respuesta hablada. Micrófono apagado.";
      }catch(err){$("micstatus").textContent="Error: "+err.message}
    };
    recorder.start();
    $("mic").textContent="Terminar grabación";
    $("micstatus").textContent="Grabando. Pulsa de nuevo para enviar; no hay escucha continua.";
  }catch(err){$("micstatus").textContent="No se pudo acceder al micrófono: "+err.message}
};

async function refreshStatus(){
  $("statusout").textContent="Consultando servicios...";
  try{
    const r=await fetch("/api/status");const d=await r.json();if(!r.ok)throw Error("No se pudo consultar el estado");
    const o=d.ollama||{},v=d.voice||{},tv=d.tv||{},cam=d.vision||{};
    $("statusout").textContent=[
      "Core: "+(d.core||"desconocido"),
      "Ollama: "+(o.reachable?"conectado":"sin conexión"),
      "Modelo "+(o.model||"desconocido")+": "+(o.model_available?"disponible":"no encontrado"),
      "Voz: "+(v.available?"Whisper instalado":"Whisper no instalado")+" · modo pulsar para hablar",
      "Palabra Ultron: "+(v.wake_word?"activa":"pendiente"),
      "OpenCV servidor: "+(cam.running?"activo":"apagado")+" · "+(cam.message||""),
      "TV TCP: "+(tv.reachable?"accesible":"sin conexión")+" · protocolo VIDAA "+(tv.protocol_verified?"validado":"sin validar")
    ].join("\n");
  }catch(e){$("statusout").textContent="Error: "+e.message}
}
$("refresh-status").onclick=refreshStatus;
refreshStatus();

async function loadHistory(){
  try{
    const r=await fetch("/api/chat/history");const d=await r.json();
    $("messages").innerHTML="";
    if(!d.messages?.length){add("Hola. Soy ULTRON. Comprueba que Ollama está activo para conversar.","bot");return}
    for(const item of d.messages){add(item.content,item.role==="user"?"user":"bot");if(item.role==="assistant")last=item.content}
  }catch{}
}
$("clear-chat").onclick=async()=>{
  if(!confirm("¿Borrar todo el historial local de conversación?"))return;
  try{
    const r=await fetch("/api/chat/reset",{method:"POST"});if(!r.ok)throw Error("No se pudo borrar");
    $("messages").innerHTML="";last="";
    add("Historial borrado. Soy ULTRON. ¿En qué te ayudo?","bot");
  }catch(e){add("Error: "+e.message,"bot")}
};
loadHistory();
