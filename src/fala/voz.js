// Voz do sistema (speechSynthesis) em português do Brasil para as falas dos personagens.
let cfg = { velocidade: 0.95, tom: 1.05, ligada: true };
let voz = null;
const temVoz = 'speechSynthesis' in window;

function escolherVoz() {
  if (!temVoz) return;
  const vs = speechSynthesis.getVoices().filter(v => /^pt(-|_)BR/i.test(v.lang));
  voz = vs.find(v => /google|natural|neural|luciana|francisca|maria/i.test(v.name)) || vs[0] || null;
}
if (temVoz) { escolherVoz(); speechSynthesis.onvoiceschanged = escolherVoz; }

export function configurarVoz(c) { cfg = { ...cfg, ...c }; }
export function vozLigada() { return temVoz && cfg.ligada; }
export function ligarVoz(v) { cfg.ligada = v; if (!v) calar(); }

// texto que vai para a voz: sem barras de fonema, aspas e quebras de linha
const limpar = t => String(t || '').replace(/\/([A-ZÇ]+)\//g, '$1').replace(/["“”]/g, '').replace(/\s*\n\s*/g, '. ');

export function calar() { if (temVoz) speechSynthesis.cancel(); }

// fala o texto; a promessa resolve quando termina (ou logo, se não houver voz)
export function falar(texto) {
  return new Promise(fim => {
    if (!vozLigada() || !texto) return fim();
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(limpar(texto));
      u.lang = 'pt-BR'; if (voz) u.voice = voz;
      u.rate = cfg.velocidade; u.pitch = cfg.tom;
      let feito = false; const ok = () => { if (!feito) { feito = true; fim(); } };
      u.onend = ok; u.onerror = ok;
      // segurança: alguns navegadores não avisam o fim
      setTimeout(ok, 1500 + limpar(texto).length * 90);
      speechSynthesis.speak(u);
    } catch (e) { fim(); }
  });
}
