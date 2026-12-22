#!/usr/bin/env python3
"""Kurs saytlarida tugma rejimi: Telegram ("Ma'lumot olish") yoki raqam oladigan forma.

  python3 tools/telegram_cta.py on  [slug ...]   # tugmalar menejer Telegramiga olib boradi
  python3 tools/telegram_cta.py off [slug ...]   # raqam oladigan formaga qaytarish
  python3 tools/telegram_cta.py status

slug = repo ichidagi papka: kurs/86, landingpage/4, landingpage.
Slug berilmasa: raqam so'raydigan hamma sahifa (kurs/* va landingpage/*). SKIP dagilar
raqam so'ramaydi, o'zi Telegram bot yoki kanalga olib boradi, shuning uchun tegilmaydi.
Forma kodi o'chirilmaydi: blok faqat belgilar orasiga qo'yiladi, `off` faylni aynan
avvalgi holiga qaytaradi. Matn yoki havolani o'zgartirish: shu faylda, keyin yana `on`.

`off` qilganda yana ikki joyni qaytarish kerak:
  - /opt/ads-billing-bot/tg_cta.py: TG_MODE = False (avto-qoida bosilishni lead deb sanaydi)
  - bitrix repo, src/lib/ads/funnel-drill.ts: TG_CTA_TO = oxirgi kun ("Sayt -> Telegram" varonkasi)
"""
import re
import sys
from pathlib import Path

USER = "uzturkmenejer"
# Tayyor xabar. {code} har odamga boshqa 6 xonali raqam: @uzturkadmin_bot shu raqamdan kim qaysi reklamadan
# yozganini topadi (/opt/uzturk-bitrix-bot/bot/menejer_profil.py code_of) — olib tashlamang. Raqam ko'rinmaydi:
# 20 ta ko'rinmas belgi (U+200B = 0, U+200C = 1) bo'lib yoziladi.
TEXT = "Assalomu alaykum!{code} Turk tili kursi haqida ma\u2018lumot olmoqchiman."
SKIP = {"kurs/barchasi", "kurs/bepul-darslar", "kurs/daraja-testi", "kurs/bepul-imtihon-kursi"}
ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- TG-CTA:START -->", "<!-- TG-CTA:END -->"
# Blok shu skriptdan OLDIN turishi shart: forma oynasi olib tashlangach, app skripti uni ulamaydi
ANCHOR = "<script>/* Kurs landinglari (/kurs/<slug>)"
LP_ANCHOR = "</body>"  # landingpage/*: forma oynasi qoladi, bosish undan oldin ushlanadi

BLOCK = START + """<style>
html body .tg-cta{display:inline-flex!important;align-items:center;justify-content:center;gap:.32em}
html body .cta.tg-cta .cta-timer{display:none!important}
html body .tg-cta .tg-ic{flex:none;width:1.12em;height:1.12em;display:block}
html body .a-cta.tg-cta .tg-ic{width:34px;height:34px}
.tg-gift{position:relative;z-index:3;margin:12px 0 4px;background:#fff;color:#0f172a;border-radius:16px;padding:11px 12px;text-align:left;box-shadow:0 12px 28px -18px rgba(2,6,23,.45);font-family:Montserrat,Outfit,system-ui,sans-serif}
.tg-gift b{display:block;font-size:13.5px;line-height:1.3;font-weight:800}
.tg-gift div{display:grid;grid-template-columns:1fr 1fr;gap:6px;margin-top:8px}
.tg-gift span{font-size:11.5px;line-height:1.25;font-weight:600;background:#f1f5f9;border-radius:9px;padding:7px 8px}
.tg-hint{position:relative;z-index:3;margin:9px 0 0;text-align:center;font:600 12.5px/1.35 Montserrat,Outfit,system-ui,sans-serif;color:#475569}
</style><script>/* Vaqtincha: tugma -> menejer Telegrami. Boshqarish: tools/telegram_cta.py */
(function(){
var CODE='';
try{CODE=String(100000+crypto.getRandomValues(new Uint32Array(1))[0]%900000)}catch(e){CODE=String(100000+Math.floor(Math.random()*900000))}
var HID=(+CODE).toString(2).padStart(20,'0').replace(/./g,function(b){return b==='1'?'\\u200c':'\\u200b'});
var ARG='uzturkmenejer?text='+encodeURIComponent('__TEXT__'.replace('{code}',HID)),LINK='https://t.me/'+ARG,APP='resolve?domain='+ARG.replace('?','&');
function ck(n){var m=document.cookie.match('(?:^|; )'+n+'=([^;]*)');return m?decodeURIComponent(m[1]):''}
/* Hisob: mview (ochildi) -> mclick (tugma) -> mopen (menejer profili ochildi: how=app ilovada, how=web t.me da). Har biri sahifaga 1 marta */
var q=new URLSearchParams(location.search),AD=q.get('ad_id')||q.get('utm_content')||'',sid='',done={};
try{sid=crypto.randomUUID()}catch(e){}
if(!sid)sid='m-'+Date.now()+'-'+Math.random().toString(16).slice(2);
function step(s,x){
  if(done[s])return;done[s]=1;
  var o={step:s,sid:sid,source:'tg-cta',path:location.pathname,ad_id:AD};
  for(var k in x)o[k]=x[k];
  var b=JSON.stringify(o);
  try{if(navigator.sendBeacon&&navigator.sendBeacon('/api/funnel',new Blob([b],{type:'application/json'})))return}catch(e){}
  try{fetch('/api/funnel',{method:'POST',headers:{'Content-Type':'application/json'},body:b,keepalive:true}).catch(function(){})}catch(e){}
}
step('mview');
/* Telefonda ilova to'g'ridan ochiladi; ochilmasa t.me sahifasiga o'tadi (mopen how=web) */
var busy=false;
function openTg(){
  var ua=navigator.userAgent||'',an=/android/i.test(ua),ios=/iphone|ipad|ipod/i.test(ua),left=false,timer;
  if(!an&&!ios){step('mopen',{how:'web'});location.href=LINK;return}
  if(busy)return;busy=true;
  function gone(){left=true;step('mopen',{how:'web'})}
  function hid(){if(document.hidden&&!left){step('mopen',{how:'app'});stop()}}
  function stop(){busy=false;clearTimeout(timer);removeEventListener('pagehide',gone);document.removeEventListener('visibilitychange',hid)}
  addEventListener('pagehide',gone);document.addEventListener('visibilitychange',hid);
  timer=setTimeout(function(){stop();if(!document.hidden){step('mopen',{how:'web'});location.href=LINK}},an?1600:2500);
  location.href=an?'intent://'+APP+'#Intent;scheme=tg;package=org.telegram.messenger;S.browser_fallback_url='+encodeURIComponent(LINK)+';end':'tg://'+APP;
}
var IC='<svg class="tg-ic" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="12" fill="#fff"/><path fill="#229ED9" d="M5.4 11.7 17 7.2c.55-.2 1.02.13.84.95l-1.98 9.32c-.14.66-.54.82-1.09.51l-3.02-2.22-1.45 1.4c-.16.16-.3.3-.61.3l.22-3.08 5.6-5.06c.24-.22-.06-.34-.38-.12l-6.92 4.36-2.98-.93c-.65-.2-.66-.65.17-.93z"/></svg>';
var HINT='\\u2191 Bosing \\u2014 Telegram orqali ma\\u2018lumotlarni yuboramiz';
var GIFT='Telegramda sizga beriladigan sovg\\u2018alar';
var NOTE='Tugmani bosing \\u2014 menejerimiz kurs, tarif va to\\u2018lov shartlari haqidagi ma\\u2018lumotlarni Telegram orqali yuboradi.';
var LP=!!document.getElementById('leadModalOverlay'),SEL=LP?'.js-open-modal':'[data-open-modal]';
var modal=document.getElementById('reg-modal');if(modal)modal.remove();
var btns=[].slice.call(document.querySelectorAll(SEL));
btns.forEach(function(b){
  b.classList.add('tg-cta');
  var l=b.querySelector('.a-cta-label,.txt');
  if(l){var o=b.querySelector('svg');if(LP&&o)o.remove();l.textContent='Ma\\u2018lumot olish';l.insertAdjacentHTML('beforebegin',IC)}
  else b.innerHTML=IC+'<span>Ma\\u2018lumot olish</span>';
});
/* yozuvlar: faqat matn tugunlari almashadi, bezaklar joyida qoladi */
var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT),n,hasGift=false,hasHint=false;
while(n=w.nextNode()){
  var p=n.parentNode.nodeName;if(p==='SCRIPT'||p==='STYLE')continue;
  var t=n.nodeValue;
  if(/Bosing\\s*\\u2014\\s*menejer/.test(t)){n.nodeValue=HINT;hasHint=true}
  else if(/Raqamingizni qoldiring/.test(t))n.nodeValue=NOTE;
  else if(LP&&/ro.yxatdan o.tsangiz/i.test(t))n.nodeValue=t.replace(/ro.yxatdan o.tsangiz/i,'yozsangiz');
  else if(LP&&/ro.yxatdan o.ting/i.test(t))n.nodeValue=t.replace(/ro.yxatdan o.ting/i,'ma\\u2018lumot oling');
  else if(LP&&/daqiqalik qo.ng.iroq/i.test(t))n.nodeValue=t.replace(/qo.ng.iroq/i,'suhbat');
  else if(/raqamingizni qoldiring/.test(t))n.nodeValue=t.replace('raqamingizni qoldiring','Telegramda yozing');
  else if(/sovg/i.test(t)&&/(o.tgan|yozilgan)/i.test(t)){n.nodeValue=(t.indexOf('\\uD83C\\uDF81')>=0?'\\uD83C\\uDF81 ':'')+GIFT;hasGift=true}
}
/* .hero ichida tugma pastga yopishgan: blok hero'dan keyin tursin, aks holda yuzni yopadi */
var f=btns[0]&&(btns[0].closest('.hero')||btns[0]);
var side=f&&f.classList.contains('hero')?' style="margin-left:16px;margin-right:16px"':'';
if(f&&!hasGift)f.insertAdjacentHTML('afterend','<div class="tg-gift"'+side+'><b>\\uD83C\\uDF81 '+GIFT+'</b><div><span>\\uD83D\\uDCD8 40 darslik o\\u2018quv reja</span><span>\\uD83C\\uDFAC 2 ta dars: Merhaba va Alifbo</span><span>\\uD83E\\uDDE0 Lug\\u2018at yodlashning 13 ta texnikasi</span><span>\\uD83D\\uDCDD Darajani aniqlash testi</span></div></div>');
if(f&&!hasHint)f.insertAdjacentHTML('afterend','<div class="tg-hint">'+HINT+'</div>');
/* click hisobi (funnel, EnrollClick) tugmaning o'zida ishlaydi, keyin bu yerda Telegram ochiladi */
document.addEventListener('click',function(e){
  if(!e.target.closest||!e.target.closest(SEL))return;
  e.preventDefault();if(LP)e.stopImmediatePropagation();
  step('mclick',{code:CODE,fbp:ck('_fbp'),fbc:ck('_fbc'),source_url:location.href});openTg();
},LP);
})();</script>""".replace("uzturkmenejer?", USER + "?").replace("__TEXT__", TEXT) + END

BLOCK_RE = re.compile(re.escape(START) + ".*?" + re.escape(END), re.S)


def slug_of(f):
    return f.parent.relative_to(ROOT).as_posix()


def all_pages():
    fs = [*ROOT.glob("kurs/*/index.html"), *ROOT.glob("landingpage/index.html"),
          *ROOT.glob("landingpage/*/index.html")]
    return sorted(f for f in fs if slug_of(f) not in SKIP)


def main():
    cmd, slugs = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if cmd == "status":
        for f in all_pages():
            print("telegram" if START in f.read_text("utf-8") else "forma   ", slug_of(f))
        return
    if cmd not in ("on", "off"):
        sys.exit(__doc__)
    out = []
    for f in [ROOT / s / "index.html" for s in slugs] or all_pages():  # avval tekshirib, keyin yozamiz
        src = f.read_bytes().decode("utf-8")
        new = BLOCK_RE.sub("", src)
        if cmd == "on":
            anchor = LP_ANCHOR if slug_of(f).startswith("landingpage") else ANCHOR
            if new.count(anchor) != 1:
                sys.exit(f"{f}: joyi topilmadi, hech narsa yozilmadi")
            new = new.replace(anchor, BLOCK + anchor)
        if new != src:
            out.append((f, new))
    for f, new in out:
        f.write_bytes(new.encode("utf-8"))
        print(cmd, slug_of(f))


main()
