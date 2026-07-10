
const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;

const reveals = document.querySelectorAll(".reveal");
const revealObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (entry.isIntersecting) {
      entry.target.classList.add("visible");
      revealObserver.unobserve(entry.target);
    }
  });
}, { threshold: .12 });
reveals.forEach((item) => revealObserver.observe(item));

const header = document.querySelector(".site-header");
function updateProgress() {
  const max = document.documentElement.scrollHeight - innerHeight;
  const value = max > 0 ? scrollY / max * 100 : 0;
  header?.style.setProperty("--scroll-progress", `${value}%`);
}
addEventListener("scroll", updateProgress, { passive: true });
updateProgress();

const dot = document.querySelector(".cursor-dot");
const ring = document.querySelector(".cursor-ring");
if (!reduceMotion && matchMedia("(pointer:fine)").matches && dot && ring) {
  let mx = 0, my = 0, rx = 0, ry = 0;
  addEventListener("mousemove", (event) => {
    mx = event.clientX;
    my = event.clientY;
    dot.style.opacity = ring.style.opacity = "1";
    dot.style.transform = `translate(${mx - 3.5}px,${my - 3.5}px)`;
  });
  function cursorLoop() {
    rx += (mx - rx) * .16;
    ry += (my - ry) * .16;
    ring.style.transform = `translate(${rx - 17}px,${ry - 17}px)`;
    requestAnimationFrame(cursorLoop);
  }
  cursorLoop();
  document.querySelectorAll("a,button,input,textarea,summary,[data-tilt]").forEach((item) => {
    item.addEventListener("mouseenter", () => ring.classList.add("hovering"));
    item.addEventListener("mouseleave", () => ring.classList.remove("hovering"));
  });
}

if (!reduceMotion && matchMedia("(pointer:fine)").matches) {
  document.querySelectorAll("[data-tilt]").forEach((card) => {
    card.addEventListener("mousemove", (event) => {
      const r = card.getBoundingClientRect();
      const x = (event.clientX - r.left) / r.width - .5;
      const y = (event.clientY - r.top) / r.height - .5;
      card.style.transform = `perspective(900px) rotateX(${-y * 7}deg) rotateY(${x * 7}deg) translateY(-3px)`;
    });
    card.addEventListener("mouseleave", () => card.style.transform = "");
  });

  document.querySelectorAll(".magnetic").forEach((button) => {
    button.addEventListener("mousemove", (event) => {
      const r = button.getBoundingClientRect();
      const x = event.clientX - r.left - r.width / 2;
      const y = event.clientY - r.top - r.height / 2;
      button.style.transform = `translate(${x * .14}px,${y * .14}px)`;
    });
    button.addEventListener("mouseleave", () => button.style.transform = "");
  });
}

const counterObserver = new IntersectionObserver((entries) => {
  entries.forEach((entry) => {
    if (!entry.isIntersecting) return;
    const element = entry.target;
    const target = Number(element.dataset.counter || 0);
    const start = performance.now();
    function tick(now) {
      const p = Math.min((now - start) / 900, 1);
      element.textContent = Math.round(target * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    }
    requestAnimationFrame(tick);
    counterObserver.unobserve(element);
  });
}, { threshold: .7 });
document.querySelectorAll("[data-counter]").forEach((el) => counterObserver.observe(el));

const canvas = document.getElementById("python-particles");
if (canvas && !reduceMotion) {
  const ctx = canvas.getContext("2d");
  let w, h, particles = [], mouse = { x: -999, y: -999 };

  function resize() {
    w = innerWidth;
    h = innerHeight;
    const dpr = Math.min(devicePixelRatio || 1, 2);
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    canvas.style.width = `${w}px`;
    canvas.style.height = `${h}px`;
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const count = Math.min(78, Math.floor(w * h / 22000));
    particles = Array.from({ length: count }, () => ({
      x: Math.random() * w,
      y: Math.random() * h,
      vx: (Math.random() - .5) * .32,
      vy: (Math.random() - .5) * .32,
      size: Math.random() * 1.7 + .6,
      yellow: Math.random() < .22
    }));
  }

  addEventListener("resize", resize);
  addEventListener("mousemove", (e) => mouse = { x: e.clientX, y: e.clientY });
  addEventListener("mouseleave", () => mouse = { x: -999, y: -999 });

  function draw() {
    ctx.clearRect(0,0,w,h);
    particles.forEach((p, i) => {
      const mdx = p.x - mouse.x, mdy = p.y - mouse.y;
      const md = Math.hypot(mdx,mdy);
      if (md < 145 && md > 0) {
        p.x += mdx / md * .5;
        p.y += mdy / md * .5;
      }
      p.x += p.vx; p.y += p.vy;
      if (p.x < -10) p.x = w + 10;
      if (p.x > w + 10) p.x = -10;
      if (p.y < -10) p.y = h + 10;
      if (p.y > h + 10) p.y = -10;

      ctx.beginPath();
      ctx.arc(p.x,p.y,p.size,0,Math.PI*2);
      ctx.fillStyle = p.yellow ? "rgba(255,212,59,.55)" : "rgba(112,207,255,.52)";
      ctx.fill();

      for (let j = i + 1; j < particles.length; j++) {
        const q = particles[j];
        const d = Math.hypot(p.x-q.x,p.y-q.y);
        if (d < 112) {
          ctx.beginPath();
          ctx.moveTo(p.x,p.y);
          ctx.lineTo(q.x,q.y);
          ctx.strokeStyle = `rgba(112,207,255,${(1-d/112)*.09})`;
          ctx.stroke();
        }
      }
    });
    requestAnimationFrame(draw);
  }
  resize();
  draw();
}

setTimeout(() => document.querySelectorAll(".flash").forEach((el) => el.remove()), 4500);

const skillObserver=new IntersectionObserver((entries)=>{entries.forEach((entry)=>{if(!entry.isIntersecting)return;const fill=entry.target.querySelector(".skill-fill");if(fill)fill.style.width=`${fill.dataset.width||0}%`;skillObserver.unobserve(entry.target);});},{threshold:.45});document.querySelectorAll(".skill-card").forEach((card)=>skillObserver.observe(card));
const lightbox=document.getElementById("gallery-lightbox");if(lightbox){const image=lightbox.querySelector("img"),title=lightbox.querySelector("h3"),description=lightbox.querySelector("p"),closeButton=lightbox.querySelector(".lightbox-close");const closeLightbox=()=>{lightbox.classList.remove("open");lightbox.setAttribute("aria-hidden","true");document.body.style.overflow="";};document.querySelectorAll(".gallery-open").forEach((button)=>button.addEventListener("click",()=>{image.src=button.dataset.image||"";image.alt=button.dataset.title||"Imagen de la galería";title.textContent=button.dataset.title||"";description.textContent=button.dataset.description||"";lightbox.classList.add("open");lightbox.setAttribute("aria-hidden","false");document.body.style.overflow="hidden";}));closeButton?.addEventListener("click",closeLightbox);lightbox.addEventListener("click",(event)=>{if(event.target===lightbox)closeLightbox();});document.addEventListener("keydown",(event)=>{if(event.key==="Escape")closeLightbox();});}
