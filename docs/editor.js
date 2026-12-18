const el = id => document.getElementById(id)
const video = el('preview')
const status = el('status')
let context, audio, transcriber
const outputs = []
function restrict(player) {
  if (!window.studio.reader) return
  player.setAttribute('controlslist','nodownload')
  player.oncontextmenu = event => event.preventDefault()
}
restrict(video)

el('source').onchange = () => {
  URL.revokeObjectURL(video.src)
  video.hidden = !el('source').files.length
  if (!video.hidden) video.src = URL.createObjectURL(el('source').files[0])
}
el('srt').onchange = () => { if (el('srt').files.length) el('mode').value = 'auto' }
el('mode').onchange = () => { el('start').disabled = el('mode').value === 'auto' }

function parseSrt(text) {
  const time = s => s.replace(',', '.').split(':').reduce((n,x) => n*60 + Number(x), 0)
  return text.trim().split(/\r?\n\s*\r?\n/).flatMap(block => {
    const match = block.match(/([\d:,\.]+)\s*-->\s*([\d:,\.]+).*\r?\n([\s\S]+)/)
    return match ? [{a:time(match[1]), b:time(match[2]), text:match[3].trim()}] : []
  })
}

async function recognize(file) {
  status.textContent = 'Whisper modeli tayyorlanmoqda…'
  const {pipeline, env} = await import('https://cdn.jsdelivr.net/npm/@huggingface/transformers@3.5.2')
  env.allowLocalModels = false
  transcriber ??= await pipeline('automatic-speech-recognition', 'Xenova/whisper-tiny', {dtype:'q8'})
  status.textContent = 'Nutq tahlil qilinmoqda…'
  const decoder = new OfflineAudioContext(1, 1, 16000)
  const buffer = await decoder.decodeAudioData(await file.arrayBuffer())
  const result = await transcriber(buffer.getChannelData(0), {
    chunk_length_s:30, stride_length_s:5, return_timestamps:true, task:'transcribe'
  })
  return result.chunks.map(({timestamp:[a,b],text}) => ({a,b:b ?? video.duration,text}))
}

function choose(lines, seconds, count) {
  const windows = lines.map(({a,text}, i) => {
    let b=a, words=''
    for (let j=i; j<lines.length && lines[j].a<a+seconds && lines[j].a<=b+5; j++) {
      b=Math.min(a+seconds, Math.max(b,lines[j].b))
      words+=' '+lines[j].text
    }
    const score=new Set(words.toLowerCase().split(/\s+/)).size + (/[?!0-9]|nega|qanday|why/i.test(text)?5:0)
    return {a,b,score}
  })
  const picks=[]
  for (const w of windows.sort((x,y)=>y.score-x.score)) {
    if (picks.every(p=>w.b<=p.a || w.a>=p.b)) picks.push(w)
    if (picks.length===count) break
  }
  return picks
}

function caption(ctx, line, t) {
  const words=line.text.split(/\s+/)
  const pos=(t-line.a)/(line.b-line.a)*words.length/4
  const i=Math.floor(pos)*4
  const text=words.slice(i,i+4).join(' ')
  ctx.save()
  ctx.translate(360,980)
  const scale=0.9+Math.min(0.1,pos%1)
  ctx.scale(scale,scale)
  ctx.font='bold 50px sans-serif'
  ctx.textAlign='center'
  ctx.fillStyle='#cbff69'
  ctx.lineWidth=8
  ctx.lineJoin='round'
  ctx.strokeText(text,0,0,640)
  ctx.fillText(text,0,0,640)
  ctx.restore()
}

async function render({a,b}, lines, idx) {
  video.pause()
  if (video.currentTime!==a) {
    await new Promise((resolve,reject)=>{
      video.onseeked=resolve
      video.onerror=reject
      video.currentTime=a
    })
  }
  const canvas=document.createElement('canvas')
  canvas.width=720
  canvas.height=1280
  const ctx=canvas.getContext('2d')
  const scale=Math.max(720/video.videoWidth,1280/video.videoHeight)
  const w=video.videoWidth*scale, h=video.videoHeight*scale
  const stream=canvas.captureStream(30)
  stream.addTrack(audio.stream.getAudioTracks()[0])
  const mimeType=['video/mp4;codecs=avc1.42E01F,mp4a.40.2','video/mp4','video/webm;codecs=vp8,opus','video/webm'].find(t=>MediaRecorder.isTypeSupported(t))
  const recorder=new MediaRecorder(stream,{mimeType, videoBitsPerSecond:4000000})
  const chunks=[]
  recorder.ondataavailable=e=>chunks.push(e.data)
  const done=new Promise((resolve,reject)=>{
    recorder.onstop=resolve
    recorder.onerror=reject
  })
  const draw=()=>{
    ctx.drawImage(video,(720-w)/2,(1280-h)/2,w,h)
    const t=video.currentTime
    const line=lines.find(l=>l.a<=t && t<l.b)
    if(line) caption(ctx,line,t)
    el('progress').value=(t-a)/(b-a)
  }
  status.textContent=idx+'-lavha yozilmoqda. Sahifani ochiq saqlang.'
  draw()
  recorder.start()
  let timer
  try {
    await video.play()
    timer=setInterval(()=>{
      draw()
      if (video.ended || video.currentTime>=b || video.error) {
        clearInterval(timer)
        recorder.stop()
        video.pause()
      }
    }, 33)
    await done
    if(video.error || !chunks.length) throw Error()
  } finally {
    clearInterval(timer)
    video.pause()
    if(recorder.state!=='inactive') recorder.stop()
    stream.getVideoTracks()[0].stop()
  }
  const url=URL.createObjectURL(new Blob(chunks,{type:mimeType}))
  outputs.push(url)
  const card=document.createElement('article')
  const player=document.createElement('video')
  player.controls=true
  player.src=url
  const link=document.createElement('a')
  link.href=url
  link.download=el('platform').value+'-'+idx+'.'+mimeType.split('/')[1].split(';')[0]
  link.textContent='↓ '+link.download
  restrict(player)
  card.append(player)
  if (!window.studio.reader) card.append(link)
  el('results').append(card)
}

el('editor').onsubmit=async event=>{
  event.preventDefault()
  if (!video.videoWidth || !Number.isFinite(video.duration)) {
    status.textContent='Video yuklanishini kuting yoki boshqa formatni tanlang.'
    return
  }
  const auto=el('mode').value==='auto'
  const start=auto?0:Number(el('start').value)
  const seconds=Number(el('duration').value), count=Number(el('count').value)
  const srt=el('srt').files[0]
  const controls=[...event.target.elements]
  controls.forEach(c=>c.disabled=true)
  video.controls=false
  video.pause()
  el('results').replaceChildren()
  outputs.splice(0).forEach(url=>URL.revokeObjectURL(url))
  try {
    if (!context) {
      context=new AudioContext()
      audio=context.createMediaStreamDestination()
      const source=context.createMediaElementSource(video)
      source.connect(audio)
      source.connect(context.destination)
    }
    await context.resume()
    let lines=srt?parseSrt(await srt.text()):auto?await recognize(el('source').files[0]):[]
    lines=lines.map(l=>({...l,b:Math.min(video.duration,l.b)}))
      .filter(l=>l.a>=0 && l.b>l.a && l.text).sort((x,y)=>x.a-y.a)
    if ((srt || auto) && !lines.length) throw Error()
    const picks=auto?choose(lines,seconds,count):Array.from({length:count},(_,i)=>({
      a:start+i*seconds,b:Math.min(video.duration,start+(i+1)*seconds)
    })).filter(p=>p.a<p.b)
    if (!picks.length) throw Error()
    el('progress').hidden=false
    for(const [i,pick] of picks.entries()) await render(pick,el('subs').checked?lines:[],i+1)
    status.textContent=picks.length+' ta lavha tayyor. Quyidan yuklab oling.'
  } catch(error) {
    console.error(error)
    status.textContent='Xatolik. Video va vaqtni tekshiring. Model yuklanmasa, SRT yoki vaqt bo‘yicha rejimni tanlang.'
  } finally {
    controls.forEach(c=>c.disabled=false)
    el('mode').onchange()
    video.controls=true
    el('progress').hidden=true
  }
}
