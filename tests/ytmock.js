// a fake YouTube player: a clock that runs while "playing", starts LAG ms after playVideo.
// localStorage mockMsg = 'late' | 'step': like the real one, its time comes in messages about 4 times a second, each a
// little old when it arrives (15-60 ms) and now and then very old (150-450 ms, the iframe busy; the ones after it wait in
// line); 'late' guesses on between messages (as the real player API can), 'step' does not. __ytTrue() is the real time.
window.__ylog=[];
(function(){
  const LAG=+(localStorage.getItem('mockLag')||180),MSG=localStorage.getItem('mockMsg')||'';
  class Player{
    constructor(el,o){this.o=o;this.t=0;this.st=-1;this.at=0;this.rate=1;this.muted=false;
      const f=document.createElement('div');f.style.cssText='width:356px;height:200px;background:#333';(typeof el==='string'?document.getElementById(el):el).replaceWith(f);
      setTimeout(()=>o.events.onReady&&o.events.onReady({target:this}),+(localStorage.getItem('mockReady')||50));   // mockReady: ms until ready (a slow phone)
      window.__ytTrue=()=>this._now();
      if(MSG){this.msg={t:0,recv:performance.now()};let last=0;let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
        const tick=()=>{const t=this._now(),late=rnd()<.15,d=late?150+rnd()*300:15+rnd()*45,due=Math.max(last,performance.now()+d);last=due;
          setTimeout(()=>{this.msg={t,recv:performance.now()}},due-performance.now());setTimeout(tick,210+rnd()*80)};tick()}}
    _now(){return this.st===1?this.t+(performance.now()-this.at)/1000*this.rate:this.t}
    _set(s){this.t=this._now();this.st=s;this.at=performance.now();if(this.msg)this.msg={t:this.t,recv:performance.now()};__ylog.push({ev:'state',s,p:performance.now(),t:this.t,muted:this.muted});this.o.events.onStateChange&&this.o.events.onStateChange({data:s,target:this})}
    playVideo(){__ylog.push({ev:'play',p:performance.now(),t:this._now()});clearTimeout(this.pt);this.pt=setTimeout(()=>this._set(1),LAG)}
    pauseVideo(){clearTimeout(this.pt);__ylog.push({ev:'pause',p:performance.now(),t:this._now()});this._set(2)}
    seekTo(t){this.t=t;this.at=performance.now();if(this.msg)this.msg={t,recv:performance.now()};__ylog.push({ev:'seek',p:performance.now(),t})}
    getCurrentTime(){if(!MSG)return this._now();const m=this.msg;return this.st===1&&MSG==='late'?m.t+(performance.now()-m.recv)/1000*this.rate:m.t}
    getPlayerState(){return this.st}
    setPlaybackRate(r){this.t=this._now();this.at=performance.now();this.rate=r}
    getPlaybackRate(){return this.rate}
    mute(){this.muted=true;__ylog.push({ev:'mute',p:performance.now()})}
    unMute(){this.muted=false;__ylog.push({ev:'unmute',p:performance.now()})}
    setVolume(v){this.vol=v;__ylog.push({ev:'vol',v,p:performance.now()})}
  }
  window.YT={Player,PlayerState:{PLAYING:1,PAUSED:2}};
  setTimeout(()=>window.onYouTubeIframeAPIReady&&window.onYouTubeIframeAPIReady(),10);
})();
