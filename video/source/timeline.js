// shared by renderer and by the sound-event generator
const ROB=[
{k:'head',title:['מענה','ללקוחות'],say:'לקוח כתב בלילה?|אני כבר מכין לו תשובה.',c1:'#1b2fd6',c2:'#0a1490',ac:'#ff8a14',desk:'#070d5c'},
{k:'doc',title:['הצעות','מחיר'],say:'נתתם לי פרטים?|קיבלתם הצעה מסודרת.',c1:'#ff9226',c2:'#ee6a00',ac:'#101a9e',desk:'#a94400'},
{k:'cal',title:['מעקב','אחרי פניות'],say:'אף פנייה לא הולכת לאיבוד.|אני זוכר הכול.',c1:'#22a39d',c2:'#0d6f70',ac:'#ff8a14',desk:'#063f44'},
{k:'env',title:['ניסוח','מיילים'],say:'אני מנסח את המיילים,|ואתם מאשרים ושולחים.',c1:'#2a3fe0',c2:'#0f1ba6',ac:'#ff8a14',desk:'#070d5c'},
{k:'gls',title:['מחקר','ובדיקה'],say:'אני בודק, משווה|ומסכם לכם את העיקר.',c1:'#ff9226',c2:'#ee6a00',ac:'#101a9e',desk:'#a94400'},
{k:'pen',title:['כתיבת','תוכן'],say:'רעיון אחד שלכם,|ואני הופך אותו לפוסט.',c1:'#22a39d',c2:'#0d6f70',ac:'#ff8a14',desk:'#063f44'}];
const T={hook:0,head:4,rob:10,robD:4,team:34,cta:38,end:44,dur:50};
const ORDER=['head','gls','pen','env','doc','cal'];
if(typeof module!=='undefined')module.exports={ROB,T,ORDER};
