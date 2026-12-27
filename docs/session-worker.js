// The last connected document closing ends the shared session. No disk storage.
let key=null;
onconnect=event=>{
  const port=event.ports[0];
  port.onmessage=({data})=>{
    if(data.action==='share' && data.key instanceof CryptoKey &&
      !data.key.extractable && data.key.algorithm.name==='AES-GCM')key=data.key;
    if(data.action==='clear')key=null;
    if(data.action==='get')port.postMessage(key);
  };
};
