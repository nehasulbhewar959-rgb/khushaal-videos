// ---------- original 2D chibi characters, outline only (box 400x700, feet at 200,700)
const BOY={paths:[
 'M120 230 C118 150 160 110 200 110 C240 110 282 150 280 230 C280 290 245 330 200 330 C155 330 120 290 120 230 Z',
 'M120 222 C100 218 98 256 122 262','M280 222 C300 218 302 256 278 262',
 'M112 222 C104 160 120 118 150 100 L146 76 L174 92 C184 74 200 66 214 70 L222 48 L236 78 C264 82 290 108 294 150 L314 146 L297 176 C300 192 296 208 288 222 C280 190 266 172 250 164 L252 186 C232 166 210 156 186 156 L190 176 C168 166 150 166 136 178 L140 160 C126 178 118 198 112 222 Z',
 'M148 200 Q165 190 182 200','M218 200 Q235 190 252 200',
 'M198 268 Q202 273 206 268','M182 290 Q200 305 218 290',
 'M140 276 l11 -4 M146 282 l11 -4','M249 272 l11 4 M243 278 l11 4',
 'M188 330 L188 350','M212 330 L212 350',
 'M118 360 C140 345 170 345 188 350 L200 365 L212 350 C230 345 260 345 282 360 C298 380 300 430 296 500 L290 540 L110 540 L104 500 C100 430 102 380 118 360 Z',
 'M150 350 L174 400 L188 353','M250 350 L226 400 L212 353',
 'M190 358 L180 540','M210 358 L220 540','M180 518 L220 518',
 'M118 365 C100 420 102 470 115 522','M282 365 C300 420 298 470 285 522',
 'M126 488 L152 498','M274 488 L248 498',
 'M130 540 L128 640 L188 640 L196 562 L204 562 L212 640 L272 640 L270 540','M200 540 L200 562',
 'M122 640 C116 666 132 676 190 672 L190 640','M210 640 L210 672 C268 676 284 666 278 640',
 'M140 656 l22 0','M238 656 l22 0'],
 eyes:[[165,240,20,25],[235,240,20,25]]};
const GIRL={paths:[
 'M125 235 C125 155 162 115 200 115 C238 115 275 155 275 235 C275 292 242 330 200 330 C158 330 125 292 125 235 Z',
 'M118 240 C95 140 140 85 200 85 C262 85 306 140 282 240 C294 300 300 350 322 382 C292 388 276 362 272 330',
 'M118 240 C106 300 100 350 78 382 C108 388 124 362 128 330',
 'M125 205 C150 178 176 152 200 140 C190 170 192 186 200 196 C210 170 230 155 252 150 C256 176 266 192 275 205',
 'M200 88 C206 105 203 124 200 140',
 'M152 205 Q166 198 180 205','M220 205 Q234 198 248 205',
 'M146 232 l-9 -6 M150 225 l-6 -8','M254 232 l9 -6 M250 225 l6 -8',
 'M198 270 Q202 275 206 270','M185 292 Q200 303 215 292',
 'M142 278 l11 -4 M148 284 l11 -4','M247 274 l11 4 M241 280 l11 4',
 'M188 330 L188 350','M212 330 L212 350',
 'M140 354 C152 330 248 330 260 354',
 'M120 362 C142 346 172 346 188 352 L200 362 L212 352 C228 346 258 346 280 362 C296 382 300 430 296 505 L292 545 L108 545 L104 505 C100 430 104 382 120 362 Z',
 'M190 358 L183 545','M210 358 L217 545',
 'M120 367 C102 420 104 472 117 525','M280 367 C298 420 296 472 283 525',
 'M128 492 L152 500','M272 492 L248 500',
 'M132 545 L130 630 L188 630 L196 566 L204 566 L212 630 L270 630 L268 545','M200 545 L200 566',
 'M130 614 L188 614','M212 614 L270 614',
 'M124 630 C118 660 132 670 190 668 L190 630','M210 630 L210 668 C268 670 282 660 276 630',
 'M146 646 l24 0','M230 646 l24 0'],
 eyes:[[166,246,21,27],[234,246,21,27]],buttons:[[172,420],[172,465],[228,420],[228,465]]};
const P2D={};
function charDraw(def,key,cx,cy,s,p,t,opt={}){ // p: draw-on 0..1, cx,cy = feet
 if(p<=0)return;if(!P2D[key])P2D[key]=def.paths.map(d=>new Path2D(d));
 const col=opt.col||'#F3D592';
 x.save();x.translate(cx,cy);
 const sway=(opt.still?0:Math.sin(t*1.6+(opt.ph||0))*.012);x.rotate(sway);
 x.scale(s*(opt.flip?-1:1),s);x.translate(-200,-700);
 x.globalAlpha*=(opt.a??1);
 x.strokeStyle=col;x.lineWidth=(opt.lw||4)/s;x.lineCap='round';x.lineJoin='round';
 x.shadowColor=opt.glowC||'rgba(255,205,130,.85)';x.shadowBlur=14;
 const n=P2D[key].length;
 P2D[key].forEach((pp,i)=>{const q=cl((p*1.25-i/n*.25)/1);if(q<=0)return;
  const L=1400;if(q<1){x.setLineDash([L*eo(q),L])}else x.setLineDash([]);x.stroke(pp)});
 x.setLineDash([]);
 // eyes with blink
 const bl=opt.noBlink?1:(()=>{const ph=(t+(opt.ph||0))%3.6;return ph<.12?Math.abs(ph-.06)/.06:1})();
 if(p>.6){const ea=eo(lin(p,.6,1));x.globalAlpha*=ea;
  for(const [ex,ey,rx,ry] of def.eyes){
   x.beginPath();x.ellipse(ex,ey,rx,Math.max(1.5,ry*bl),0,0,6.283);x.stroke();
   if(bl>.4){x.beginPath();x.arc(ex+ (opt.look||0)*4,ey+5,rx*.66,0,6.283);x.stroke();
    x.fillStyle=col;x.beginPath();x.arc(ex-5+(opt.look||0)*4,ey-4,5,0,6.283);x.fill();x.beginPath();x.arc(ex+6+(opt.look||0)*4,ey+10,2.2,0,6.283);x.fill()}}
  if(def.buttons)for(const [bx,by] of def.buttons){x.beginPath();x.arc(bx,by,5,0,6.283);x.stroke()}}
 // soft ground shadow line
 x.globalAlpha*=.35;x.beginPath();x.ellipse(200,688,110,10,0,0,6.283);x.stroke();
 x.restore()}
const boy=(cx,cy,s,p,t,o)=>charDraw(BOY,'boy',cx,cy,s,p,t,o);
const girl=(cx,cy,s,p,t,o)=>charDraw(GIRL,'girl',cx,cy,s,p,t,o);
