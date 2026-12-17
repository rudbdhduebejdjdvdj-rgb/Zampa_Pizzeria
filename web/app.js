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
