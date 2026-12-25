import { mkdir, writeFile } from 'node:fs/promises';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const escape = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const cream = '#f3e8c7', dark = '#104c49', ink = '#152d2c';
const palette = ['#309c87','#f5b52b','#f36b44','#1b5b58','#fff7db','#e5a264','#50c7b1'];
const shades = (color, factor) => {
  const h = parseInt(color.slice(1), 16);
  return '#' + [h >> 16, (h >> 8) & 255, h & 255].map(n => Math.round(Math.min(255, n*factor)).toString(16).padStart(2,'0')).join('');
};
const pt = (p) => p.map(n=>n.toFixed(1)).join(',');
const polygon = (points, color) => '<polygon points="'+points.map(pt).join(' ')+'" fill="'+color+'"/>';
const label = (x,y,text,size,color,weight=600,align='start') => '<text x="'+x+'" y="'+y+'" text-anchor="'+align+'" font-family="Arial, Helvetica, sans-serif" font-size="'+size+'" font-weight="'+weight+'" fill="'+color+'">'+escape(text)+'</text>';
const svg = (w,h,desc,body) => '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 '+w+' '+h+'" width="'+w+'" height="'+h+'" role="img" aria-label="'+escape(desc)+'"><title>'+escape(desc)+'</title>'+body+'</svg>\n';

function prism(project, x, y, h, color, width=.86, depth=.86) {
  const a=project(x,y,0),b=project(x+width,y,0),c=project(x+width,y+depth,0),d=project(x,y+depth,0);
  const A=project(x,y,h),B=project(x+width,y,h),C=project(x+width,y+depth,h),D=project(x,y+depth,h);
  return polygon([a,b,B,A],shades(color,.76))+polygon([d,c,C,D],shades(color,.86))+polygon([b,c,C,B],shades(color,.93))+polygon([A,B,C,D],shades(color,1.12));
}

function statsSvg(data, streak) {
  const w=900,h=520, weeks=data.weeks.slice(-16);
  const count=data.weeks.flat().reduce((n,d)=>n+Number(d.count||0),0);
  const vals=[count,data.commits,data.pullRequests,streak];
  const captions=['contributions','commits','pull requests','day streak'];
  const colors=['#fff5d6','#f6b830','#71d6bb','#ff875f'];
  const desc=vals.map((n,i)=>n+' '+captions[i]).join(', ')+'. 3D graph of the last 16 weeks.';
  let body='<rect width="900" height="520" fill="'+dark+'"/>';
  const X=[44,270,475,711];
  vals.forEach((v,i)=>{body+=label(X[i],71,String(v),62,colors[i],800);body+=label(X[i]+3,105,captions[i],25,'#f6edd4',700);});
  const project=(x,y,z)=>[95+x*42+y*14,389-x*5.2+y*15-z];
  const bottom=[project(-.28,-.28,-13), project(16,-.28,-13), project(16,7,-13),project(-.28,7,-13)];
  const top=[project(-.28,-.28,0), project(16,-.28,0), project(16,7,0),project(-.28,7,0)];
  body+=polygon(bottom.map(([x,y])=>[x+6,y+9]),'#0b3636');
  body+=polygon([bottom[3],bottom[2],top[2],top[3]],'#183e3d');
  body+=polygon([bottom[1],bottom[2],top[2],top[1]],'#244744');
  body+=polygon(top,'#345956');
  for(let j=0;j<7;j++) for(let i=15;i>=0;i--) {
    const week=weeks[i];const day=week?.find(d=>new Date(d.date+'T00:00Z').getUTCDay()===j);
    const n=Number(day?.count||0);const corners=[project(i,j,0),project(i+.87,j,0),project(i+.87,j+.86,0),project(i,j+.86,0)];
    body+=polygon(corners,n?'#41857b':'#426e65');
    if(n){const color=n>=12?'#f36b44':n>=7?'#f6b830':n>=4?'#75d7b8':'#329d88';const hh=Math.min(212,16+n*10.1);body+=prism(project,i,j,hh,color);}
  }
  body+=label(858,491,'last 16 weeks',19,'#b0d7c8',500,'end');
  return {markup:svg(w,h,desc,body),desc};
}
function languageSvg(shares) {
  const w=900,h=492;
  let rows=shares.slice(0,6).map(x=>({name:x.name,percent:x.squares}));
  if(shares.length>6){rows=shares.slice(0,5).map(x=>({name:x.name,percent:x.squares}));rows.push({name:'Other',percent:shares.slice(5).reduce((sum,r)=>sum+r.squares,0)});}
  const desc='Languages by public repository code bytes: '+rows.map(x=>x.name+' '+x.percent+'%').join(', ')+'.';
  let body='<rect width="900" height="492" fill="'+cream+'"/>';
  const max=Math.max(1,...rows.map(x=>x.percent)), spacing=850/Math.max(1,rows.length);
  rows.forEach((row,i)=>{
    const x=25+spacing*(i+.5), y=360, height=Math.max(25,290*(row.percent/max));
    const color=palette[i%palette.length], r=51;
    body+='<ellipse cx="'+(x+18)+'" cy="'+(y+5)+'" rx="55" ry="16" fill="#a49678" opacity=".44"/>';
    body+='<ellipse cx="'+x+'" cy="'+(y+6)+'" rx="'+(r+6)+'" ry="15" fill="#243a36"/>';
    body+='<ellipse cx="'+x+'" cy="'+y+'" rx="'+(r+3)+'" ry="14" fill="#52665a"/>';
    const project=(u,v,z)=>[x-38+u*76+v*16, y-12-u*7+v*22-z];
    body+=prism(project,0,0,height,color,1,1);
    body+=label(x,414,row.percent+'%',32,ink,800,'middle');
    body+=label(x,445,row.name==='Jupyter Notebook'?'Jupyter':row.name,Math.min(21,row.name.length>13?17:21),ink,700,'middle');
  });
  return {markup:svg(w,h,desc,body),desc};
}
const projects=[
 ['myx','https://github.com/midhunkrishnan-131/myx-ai-windows','MYX AI: Security checks for sites and Windows PCs.'],
 ['diya','https://github.com/midhunkrishnan-131/calling_agent','Diya: Answers calls from your own docs.'],
 ['lumo','https://github.com/lumo-search/lumo-search-platform','LUMO: Private search with cited AI answers.'],
 ['codedoctor','https://github.com/midhunkrishnan-131/CodeDoctor--AI','CodeDoctor AI: Runs your code, explains the bug.'],
 ['devassist','https://github.com/midhunkrishnan-131/LLM-cli-client','DevAssist: Terminal AI assistant that counts every token and what it costs.'],
];
const links=[
 ['linkedin','https://www.linkedin.com/in/midhun-krishnan-342084436/','LinkedIn'],
 ['portfolio','https://midhunkrishnan-131.github.io/github-portfolio/','Portfolio'],
 ['email','mailto:midhunmaddy84@gmail.com','Email']
];
const about1="I'm an AI Systems Engineer at Reach Us Business Hub in Thiruvananthapuram, Kerala. I build backends and AI apps: RAG, agents, calling bots and the plumbing behind them.";
const about2="I started in IT support and taught myself Python. After hours I write transformers and small language models from scratch, on one laptop with an 8 GB GPU.";
const heroAlt='Midhun Krishnan, AI Systems Engineer. Animated 3D scene of a developer at a desk with a neural network and GPU.';
const pathAlt='Career path, start to now: Nov 2024: ICICI Prudential, IT support, then self-taught Python; 2026: BlackBox Learning, Generative AI Developer program; Aug 2026: PRCEPTION, SEO and web development intern; Dec 2026: Reach Us Business Hub, AI Systems Engineer.';
const stackAlt='Python, FastAPI, TypeScript, JavaScript, React, Node.js, Express, Vite, PostgreSQL, SQLite, Qdrant, Gemini, Groq, Ollama, Git.';
const achievementsAlt='Pair Extraordinaire, Pull Shark x2, YOLO, Quickdraw.';

function markup(prefix, stats, langs, html=false){
  const img=(src,alt,width='680')=>{
    const hd=src.replace(/\.gif$/, '-60fps.webp');
    const mobile = /^(artwork\/(hero|journey-connected|stack|achievements|devassist)|cards\/artwork-(stats|languages))\.gif$/.test(src) ? '<source media="(max-width: 600px)" type="image/webp" srcset="'+prefix+src.replace(/\.gif$/, '-mobile-60fps.webp')+'" />' : '';
    return '<picture>'+mobile+'<source type="image/webp" srcset="'+prefix+hd+'" /><img src="'+prefix+hd+'" width="'+width+'" alt="'+escape(alt)+'" /></picture>';
  };
  const linked=(item,w)=>'<a href="'+item[1]+'">'+img('artwork/'+item[0]+'.gif',item[2],w)+'</a>';
  const row=(items,w)=>'<p align="center">\n  '+items.map(it=>linked(it,w)).join('\n  ')+'\n</p>';
  const p=(src,alt,w='680')=>'<p align="center">\n  '+img(src,alt,w)+'\n</p>';
  const heading=t=>html?'<h2>'+escape(t)+'</h2>':'## '+t;
  const para=t=>html?'<p>'+escape(t)+'</p>':t;
  return [
    p('artwork/hero.gif',heroAlt),
    heading("Hi, I'm Midhun"),para(about1),para(about2),
    heading('My path'),p('artwork/journey-connected.gif',pathAlt),
    heading('What I build with'),p('artwork/stack.gif',stackAlt),
    heading('Projects'),row(projects.slice(0,2),'300'),row(projects.slice(2,4),'300'),row(projects.slice(4),'620'),
    heading('My GitHub in 3D'),p('cards/artwork-stats.gif',stats.desc),
    heading('Languages'),p('cards/artwork-languages.gif',langs.desc),
    heading('Achievements'),p('artwork/achievements.gif',achievementsAlt,'620'),
    heading('Say hello'),row(links,'170')
  ].join('\n\n')+'\n';
}

export async function renderArtwork(data, streak, shares, root) {
  const stats=statsSvg(data,streak), langs=languageSvg(shares);
  await mkdir(path.join(root,'profile/cards'),{recursive:true});
  execFileSync(process.env.PYTHON || (process.platform === 'win32' ? 'python' : 'python3'), [path.join(root,'profile/animated_charts.py'),path.join(root,'profile/cards')], {input: JSON.stringify({data, streak, shares}), stdio: ['pipe','inherit','inherit']});
  await Promise.all([
    writeFile(path.join(root,'profile/cards/artwork-stats.svg'),stats.markup),
    writeFile(path.join(root,'profile/cards/artwork-languages.svg'),langs.markup),
    writeFile(path.join(root,'README.md'),'<!-- Profile artwork and live figures are rendered by profile/artwork-render.mjs. -->\n\n'+markup('profile/',stats,langs)),
    writeFile(path.join(root,'profile/preview.html'),'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Midhun Krishnan · Profile preview</title><style>body{margin:0;background:#0d1117;color:#e6edf3;font:16px/1.55 Arial,sans-serif}main{max-width:720px;margin:24px auto;padding:0 20px}h2{font-size:24px;margin:22px 0 12px}img{vertical-align:middle;height:auto;max-width:100%}p{margin:10px 0}a{text-decoration:none}</style></head><body><main>'+markup('',stats,langs,true)+'</main></body></html>\n')
  ]);
}



