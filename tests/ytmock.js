// a fake YouTube player: a clock that runs while "playing", starts LAG ms after playVideo
window.__ylog=[];
(function(){
  const LAG=+(localStorage.getItem('mockLag')||180);
  class Player{
    constructor(el,o){this.o=o;this.t=0;this.st=-1;this.at=0;this.rate=1;this.muted=false;
      const f=document.createElement('div');f.style.cssText='width:356px;height:200px;background:#333';(typeof el==='string'?document.getElementById(el):el).replaceWith(f);
      setTimeout(()=>o.events.onReady&&o.events.onReady({target:this}),50)}
    _now(){return this.st===1?this.t+(performance.now()-this.at)/1000*this.rate:this.t}
    _set(s){this.t=this._now();this.st=s;this.at=performance.now();__ylog.push({ev:'state',s,p:performance.now(),t:this.t,muted:this.muted});this.o.events.onStateChange&&this.o.events.onStateChange({data:s,target:this})}
    playVideo(){__ylog.push({ev:'play',p:performance.now(),t:this._now()});clearTimeout(this.pt);this.pt=setTimeout(()=>this._set(1),LAG)}
    pauseVideo(){clearTimeout(this.pt);__ylog.push({ev:'pause',p:performance.now(),t:this._now()});this._set(2)}
    seekTo(t){this.t=t;this.at=performance.now();__ylog.push({ev:'seek',p:performance.now(),t})}
    getCurrentTime(){return this._now()}
    getPlayerState(){return this.st}
    setPlaybackRate(r){this.t=this._now();this.at=performance.now();this.rate=r}
    getPlaybackRate(){return this.rate}
    mute(){this.muted=true;__ylog.push({ev:'mute',p:performance.now()})}
    unMute(){this.muted=false;__ylog.push({ev:'unmute',p:performance.now()})}
    setVolume(){}
  }
  window.YT={Player,PlayerState:{PLAYING:1,PAUSED:2}};
  setTimeout(()=>window.onYouTubeIframeAPIReady&&window.onYouTubeIframeAPIReady(),10);
})();
