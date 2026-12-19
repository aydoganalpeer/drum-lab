// a fake YouTube player: a clock that runs while "playing", starts LAG ms after playVideo.
// localStorage mockMsg = 'late' | 'step': like the real one, its time comes in messages about 4 times a second, each a
// little old when it arrives (15-60 ms) and now and then very old (150-450 ms, the iframe busy; the ones after it wait in
// line); 'late' guesses on between messages (as the real player API can), 'step' does not. __ytTrue() is the real time.
window.__ylog=[];
(function(){
  const LAG=+(localStorage.getItem('mockLag')||180),MSG=localStorage.getItem('mockMsg')||'';
  // mockAd = 'frozen:MS' | 'dur:MS': an ad of MS ms at the first play. 'frozen': the player says "playing" and the song's time
  // stands still; 'dur': the time runs from 0 (the ad's own), getDuration is the ad's (15 s), getVideoData another id.
  // Pausing the ad pauses it; a seek during the ad is where the song starts after it. Then: buffering, and the song plays.
  const AD=(localStorage.getItem('mockAd')||'').split(':');
  class Player{
    constructor(el,o){this.o=o;this.t=0;this.st=-1;this.at=0;this.rate=1;this.muted=false;this.ad=AD[0]?{kind:AD[0],ms:+AD[1]||3000,used:0,on:false,done:false}:null;
      const f=document.createElement('div');f.style.cssText='width:356px;height:200px;background:#333';(typeof el==='string'?document.getElementById(el):el).replaceWith(f);
      setTimeout(()=>o.events.onReady&&o.events.onReady({target:this}),+(localStorage.getItem('mockReady')||50));   // mockReady: ms until ready (a slow phone)
      window.__ytTrue=()=>this._now();
      if(MSG){this.msg={t:0,recv:performance.now()};let last=0;let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647;
        const tick=()=>{const t=this._rep(),late=rnd()<.15,d=late?150+rnd()*300:15+rnd()*45,due=Math.max(last,performance.now()+d);last=due;
          setTimeout(()=>{this.msg={t,recv:performance.now()}},due-performance.now());setTimeout(tick,210+rnd()*80)};tick()}}
    _now(){return this.st===1&&!(this.ad&&this.ad.on)?this.t+(performance.now()-this.at)/1000*this.rate:this.t}
    _adT(){const a=this.ad;return (a.used+(this.st===1?performance.now()-a.at:0))/1000}
    _rep(){return this.ad&&this.ad.on&&this.ad.kind==='dur'?this._adT():this._now()}
    _adGo(){const a=this.ad;if(!a||a.done)return;a.on=true;a.at=performance.now();clearTimeout(a.tm);
      a.tm=setTimeout(()=>{a.used=a.ms;a.on=false;a.done=true;__ylog.push({ev:'adend',p:performance.now()});this._set(3);this.pt=setTimeout(()=>this._set(1),60)},a.ms-a.used)}
    _set(s){this.t=this._now();if(this.ad&&this.ad.on&&this.st===1&&s!==1){this.ad.used+=performance.now()-this.ad.at;clearTimeout(this.ad.tm)}this.st=s;if(s===1&&this.ad&&!this.ad.done)this._adGo();this.at=performance.now();if(this.msg)this.msg={t:this.t,recv:performance.now()};__ylog.push({ev:'state',s,p:performance.now(),t:this.t,muted:this.muted});this.o.events.onStateChange&&this.o.events.onStateChange({data:s,target:this})}
    playVideo(){__ylog.push({ev:'play',p:performance.now(),t:this._now()});clearTimeout(this.pt);this.pt=setTimeout(()=>this._set(1),LAG)}
    pauseVideo(){clearTimeout(this.pt);__ylog.push({ev:'pause',p:performance.now(),t:this._now()});this._set(2)}
    seekTo(t){this.t=t;this.at=performance.now();if(this.msg)this.msg={t,recv:performance.now()};__ylog.push({ev:'seek',p:performance.now(),t})}
    getDuration(){return this.ad&&this.ad.on&&this.ad.kind==='dur'?15:600}
    getVideoData(){return {video_id:this.ad&&this.ad.on&&this.ad.kind==='dur'?'adAdAdAdAd0':this.o.videoId}}
    getCurrentTime(){if(!MSG)return this._rep();const m=this.msg;return this.st===1&&MSG==='late'?m.t+(performance.now()-m.recv)/1000*this.rate:m.t}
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
