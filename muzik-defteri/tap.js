/* Zamanlama ölçeri: ses hattında, ana iş parçacığından bağımsız çalışır. Tıklamanın tam hangi örnekte çıktığını bildirir. */
class Tap extends AudioWorkletProcessor{constructor(){super();this.last=-1e9}
  process(inputs){const d=inputs[0]&&inputs[0][0];if(d)for(let i=0;i<d.length;i++)if(Math.abs(d[i])>.02){const k=currentFrame+i;if(k-this.last>sampleRate*.1)this.port.postMessage(k/sampleRate);this.last=k}return true}}
registerProcessor('tap',Tap);
